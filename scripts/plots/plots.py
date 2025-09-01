import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from mpl_toolkits.axes_grid1.inset_locator import inset_axes
import tkinter as tk
from tkinter import filedialog, simpledialog
from scipy.stats import gaussian_kde

def process_delays(data_frame, is_wifi, all_delays):
    #Calculates transmission delays from a DataFrame and populates delay lists.
    for row in data_frame.itertuples():
        rx_time_s = row.Timestamp_s_rx
        rx_time_ns = row.Timestamp_ns_rx
        tx_time_s = row.Timestamp_s_tx
        tx_time_ns = row.Timestamp_ns_tx

        if tx_time_s != 0 and tx_time_ns != 0 and rx_time_s != 0 and rx_time_ns != 0:
            diff_s = rx_time_s - tx_time_s
            diff_ns = rx_time_ns - tx_time_ns
            diff = diff_s + diff_ns * 1e-9
            all_delays.append(diff)
        else:
            print(f"Skipping packet {row.ID} due to zero timestamp")
            continue

def load_multiple_wifi_datasets():
    root = tk.Tk()
    root.withdraw()
    datasets = {}
    add_more = True
    while add_more:
        # Ask for identifier
        identifier = simpledialog.askstring("Dataset Name", "Enter a name for this WiFi dataset:")
        if not identifier:
            break
        # Select files
        rx_file = filedialog.askopenfilename(title=f"Select RECEIVER log for {identifier}")
        if not rx_file:
            break
        tx_file = filedialog.askopenfilename(title=f"Select SENDER log for {identifier}")
        if not tx_file:
            break
        # Load and merge
        rx = pd.read_csv(rx_file)
        tx = pd.read_csv(tx_file)
        merged = pd.merge(rx, tx, on="ID", suffixes=('_rx', '_tx'), how='inner')
        # Prepare arrays
        all_delays = []
        process_delays(merged, is_wifi=True, all_delays=all_delays)
        # Store in dict
        datasets[identifier] = {
            'merged': merged,
            'all_delays': all_delays
        }
        # Ask if user wants to add another
        add_more = simpledialog.askstring("Add Another?", "Add another WiFi dataset? (y/n)")
        if not add_more or add_more.lower() != 'y':
            break
    return datasets

# Initialize Tkinter and get user input for plot titles
root = tk.Tk()
root.withdraw()
plot_title_suffix = simpledialog.askstring("Plot Title", "Enter a general name for this analysis (e.g., 'Test Case 1'):")
if not plot_title_suffix:
    plot_title_suffix = "Default Analysis" # Provide a default if the user cancels

wifi_datasets = load_multiple_wifi_datasets()

# Choose time unit based on all delays from all loaded datasets
all_delays_combined = []
for ds in wifi_datasets.values():
    all_delays_combined.extend(ds['all_delays'])

def choose_time_unit(values):
    if not values:
        return "s", 1
    max_val = max(abs(np.min(values)), abs(np.max(values)))
    if max_val >= 1:
        return "s", 1
    elif max_val >= 1e-3:
        return "ms", 1e3
    elif max_val >= 1e-6:
        return "μs", 1e6
    else:
        return "ns", 1e9

unit, factor = choose_time_unit(all_delays_combined)

# Scale delays for all loaded wifi datasets
for ds in wifi_datasets.values():
    ds['all_delays_scaled'] = [v * factor for v in ds['all_delays']]

# CDF plot for all WiFi datasets (only loaded via UI)
datasets_to_plot = [(name, ds['all_delays_scaled']) for name, ds in wifi_datasets.items()]
colors = ['blue', 'orange', 'green', 'red', 'purple', 'brown', 'cyan', 'magenta']
# for i, (label, arr) in enumerate(datasets_to_plot):
#     if len(arr) == 0:
#         continue
#     sorted_delays = np.sort(arr)
#     cdf = np.arange(1, len(sorted_delays) + 1) / len(sorted_delays)
#     color = colors[i % len(colors)]
#     plt.plot(sorted_delays, cdf, color=color, label=label)
# plt.xlabel(f'Delay ({unit})')
# plt.ylabel('Cumulative Probability')
# plt.title(f'CDF ({plot_title_suffix})')
# plt.legend()
# plt.grid(True, linestyle='--', alpha=0.5)
# plt.tight_layout()
# plt.savefig(f'cdf_all_wifi_{plot_title_suffix}.pdf')
#plt.show()

# Boxplot of all delays (using explicit loop over datasets_to_plot)
plt.figure(figsize=(2 * len(datasets_to_plot), 6))
data_to_plot = []
labels = []
for i, (label, arr) in enumerate(datasets_to_plot):
    data_to_plot.append(arr)
    labels.append(label)
bp = plt.boxplot(data_to_plot, vert=True, patch_artist=True, showfliers=False, showmeans=True, labels=labels)
for i, patch in enumerate(bp['boxes']):
    color = colors[i % len(colors)]
    patch.set_facecolor(color)
    patch.set_alpha(0.7)
plt.ylabel(f'Delay ({unit})')
plt.title(f'Boxplot ({plot_title_suffix})')
plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig(f'boxplot_{plot_title_suffix}.pdf')
#plt.show()

# --- New: Bar plot for Median, 99th, and 99.9th percentiles ---
import matplotlib.ticker as mticker

# Calculate statistics for each dataset
medians = []
p99s = []
p999s = []
for label, arr in datasets_to_plot:
    arr_np = np.array(arr)
    if len(arr_np) > 0:
        medians.append(np.median(arr_np))
        p99s.append(np.percentile(arr_np, 99))
        p999s.append(np.percentile(arr_np, 99.9))
    else:
        medians.append(0)
        p99s.append(0)
        p999s.append(0)

x_labels = ['Median', '99%', '99.9%']
bar_width = 0.8 / len(datasets_to_plot) if len(datasets_to_plot) > 0 else 0.2
x = np.arange(len(x_labels))

plt.figure(figsize=(8, 6))
for i, (label, color) in enumerate(zip(labels, colors)):
    values = [medians[i], p99s[i], p999s[i]]
    plt.bar(x + i * bar_width, values, width=bar_width, color=color, alpha=0.7, label=label)
plt.xticks(x + bar_width * (len(datasets_to_plot) - 1) / 2, x_labels)
plt.ylabel(f'Delay ({unit})')
plt.title(f'Percentiles ({plot_title_suffix})')
plt.legend()
plt.grid(True, axis='y', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig(f'percentile_bars_{plot_title_suffix}.pdf')
#plt.show()

# --- New: Histogram for each dataset up to 90th percentile ---
for i, (label, arr) in enumerate(datasets_to_plot):
    arr_np = np.array(arr)
    if len(arr_np) == 0:
        continue
    p90 = np.percentile(arr_np, 90)
    arr_clipped = arr_np[arr_np <= p90]
    plt.figure(figsize=(8, 5))
    plt.hist(arr_clipped, bins=50, color= "blue", edgecolor='black', alpha=0.7)
    plt.xlabel(f'Delay ({unit})')
    plt.ylabel('Count')
    plt.title(f'Histogram 90th percentile ({label}, {plot_title_suffix})')
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.tight_layout()
    safe_label = label.replace(' ', '_').replace('(', '').replace(')', '').replace('/', '_')
    plt.savefig(f'boxplot_hist90_{safe_label}_{plot_title_suffix}.pdf')
    #plt.show()





