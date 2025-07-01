import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from mpl_toolkits.axes_grid1.inset_locator import inset_axes

#Load data wifi
rx_tstamps_wifi = pd.read_csv("../../data/results/01.07/wifi_mid_g/delay_uc/big_data/receiver_log.csv")
tx_tstamps_wifi = pd.read_csv("../../data/results/01.07/wifi_mid_g/delay_uc/big_data/sender_log.csv")
#trans_count = pd.read_csv("packet_counts_25.06_wifi_far_g_beacon10.csv")

#Load data wifi default
rx_tstamps_wifi_default = pd.read_csv("../../data/results/01.07/wifi_mid_g/delay_uc/receiver_log.csv")
tx_tstamps_wifi_default = pd.read_csv("../../data/results/01.07/wifi_mid_g/delay_uc/sender_log.csv")
#trans_count_default = pd.read_csv("packet_counts_25.06_wifi_far_g_beacon65535.csv")

#Load data cable
# rx_tstamps_cable = pd.read_csv("receiver_log_cable.csv")
# tx_tstamps_cable = pd.read_csv("sender_log_cable.csv")


merged_wifi = pd.merge(rx_tstamps_wifi, tx_tstamps_wifi, on="ID", suffixes=('_rx', '_tx'), how='inner')
#merged_wifi = pd.merge(merged_wifi, trans_count, on="ID", how='inner')

merged_wifi_default = pd.merge(rx_tstamps_wifi_default, tx_tstamps_wifi_default, on="ID", suffixes=('_rx', '_tx'), how='inner')
#merged_wifi_default = pd.merge(merged_wifi_default, trans_count_default, on="ID", how='inner')

#merged_cable = pd.merge(rx_tstamps_cable, tx_tstamps_cable, on="ID", suffixes=('_rx', '_tx'), how='inner')


#Delays for cable
all_delays_cable = []

#Delays for default case wifi
delays_by_count_default_wifi = {count: [] for count in range(1, 8)}
all_delays_default_wifi = []
delays_first_default_wifi = []
delays_retrans_default_wifi = []

#Delays for wifi
delays_by_count = {count: [] for count in range(1, 8)}
all_delays_wifi = []
delays_first_wifi = []
delays_retrans_wifi = []

#Print out information
#number_of_zero_retrans = len(merged_wifi[merged_wifi['Transmis_Count'] == 0])
number_of_packets_wifi = len(merged_wifi)
print(f"Lost packets: wifi: {100000 - number_of_packets_wifi}")
#print(f"Zero retransmissions: wifi: {number_of_zero_retrans}")
#number_of_zero_retrans_default = len(merged_wifi_default[merged_wifi_default['Transmis_Count'] == 0])
number_of_packets_wifi_default = len(merged_wifi_default)
print(f"Lost packets: wifi default: {100000 - number_of_packets_wifi_default}")
#print(f"Zero retransmissions: wifi default: {number_of_zero_retrans_default}")



def process_delays(data_frame, is_wifi, all_delays, delays_by_count=None, delays_first=None, delays_retrans=None):
    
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

            # if is_wifi:
            #     count = row.Transmis_Count
            #     if count == 0:
            #         delays_by_count[1].append(diff)  # Treat count 0 as first transmission
            #     else:
            #         delays_by_count[count].append(diff)
                
            #     if count <= 1:
            #         delays_first.append(diff)
            #     else:
            #         delays_retrans.append(diff)
        else:
            print(f"Skipping packet {row.ID} due to zero timestamp")
            continue

# Process wifi data
process_delays(merged_wifi, is_wifi=True, all_delays=all_delays_wifi, delays_by_count=delays_by_count, delays_first=delays_first_wifi, delays_retrans=delays_retrans_wifi)

# Process default wifi data
process_delays(merged_wifi_default, is_wifi=True, all_delays=all_delays_default_wifi, delays_by_count=delays_by_count_default_wifi, delays_first=delays_first_default_wifi, delays_retrans=delays_retrans_default_wifi)

# Process cable data
#process_delays(merged_cable, is_wifi=False, all_delays=all_delays_cable)


def choose_time_unit(values):
    max_val = max(abs(np.min(values)), abs(np.max(values)))
    if max_val >= 1:
        return "s", 1
    elif max_val >= 1e-3:
        return "ms", 1e3
    elif max_val >= 1e-6:
        return "μs", 1e6
    else:
        return "ns", 1e9
    

# Choose time unit
unit, factor = choose_time_unit(all_delays_wifi)
# Scale delays wifi
#delays_by_count_wifi_scaled = {count: [v * factor for v in vals] for count, vals in delays_by_count.items()}
delays_first_wifi_scaled = [v * factor for v in delays_first_wifi]
delays_retrans_wifi_scaled = [v * factor for v in delays_retrans_wifi]
all_delays_wifi_scaled = [v * factor for v in all_delays_wifi]
#Scale delays default wifi
#delays_by_count_default_wifi_scaled = {count: [v * factor for v in vals] for count, vals in delays_by_count_default_wifi.items()}
delays_first_default_wifi_scaled = [v * factor for v in delays_first_default_wifi]
all_delays_default_wifi_scaled = [v * factor for v in all_delays_default_wifi]
delays_retrans_default_wifi_scaled = [v * factor for v in delays_retrans_default_wifi]
# Scale delays cable
all_delays_cable_scaled = [v * factor for v in all_delays_cable]
#print(f"Max delay: {max(all_delays_wifi_scaled)} {unit}")

# Histogramm default wifi vs wifi
plt.figure(figsize=(10, 6))
plt.hist(all_delays_default_wifi_scaled, bins=100, alpha=0.7, label='Default Wifi', color='blue', edgecolor='black')
plt.hist(all_delays_wifi_scaled, bins=100, alpha=0.7, label='Wifi', color='orange', edgecolor='black')
plt.xlabel(f'Delay ({unit})')
plt.ylabel('Count')
plt.title('Histogram of RX-TX Delays: Default Wifi vs Wifi')
plt.legend()
plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig("Hist_Def_vs_Test.png")
plt.show()



# Histogram with logarithmic x-axis
# plt.figure(figsize=(10, 6))
# plt.hist(all_delays_wifi_scaled, bins=100, color='blue', edgecolor='black', alpha=0.7)
# plt.xscale('log')
# plt.xlabel(f'Delay ({unit}) [log scale]')
# plt.ylabel('Count')
# plt.title('Histogram of RX-TX Delays (Logarithmic X-Axis)')
# plt.grid(True, which='both', linestyle='--', alpha=0.5)
# plt.tight_layout()
# plt.savefig("rx_tx_delay_histogram_logx.png")


# Histogram with inset Default wifi vs wifi
min_zoom = np.min(all_delays_default_wifi_scaled)
max_zoom = np.percentile(all_delays_default_wifi_scaled, 75)

plt.figure(figsize=(10, 6))
# Main histogram
plt.hist(all_delays_default_wifi_scaled, bins=20, color='blue', edgecolor='black', alpha=0.7, label='Default Wifi')
plt.hist(all_delays_wifi_scaled, bins=20, color='orange', edgecolor='black', alpha=0.7, label='Wifi')
plt.xlabel(f'Delay ({unit})')
plt.ylabel('Count')
plt.title('Histogram of RX-TX Delays: Default Wifi vs Wifi with Inset')
plt.legend(loc='lower right')
plt.grid(True, linestyle='--', alpha=0.5)

# Filter data for the inset
inset_data_default = [d for d in all_delays_default_wifi_scaled if min_zoom <= d <= max_zoom]
inset_data_wifi = [d for d in all_delays_wifi_scaled if min_zoom <= d <= max_zoom]

ax_inset = inset_axes(plt.gca(), width="40%", height="40%", loc='upper right')
ax_inset.hist(inset_data_default, bins=50, color='blue', edgecolor='black', alpha=0.7) # Using 50 bins for inset
ax_inset.hist(inset_data_wifi, bins=50, color='orange', edgecolor='black', alpha=0.7) # Using 50 bins for inset
ax_inset.set_xlim(min_zoom, max_zoom)
ax_inset.set_xlabel('')
ax_inset.set_ylabel('')
ax_inset.set_title(f'Zoom: {min_zoom:.2f}–{max_zoom:.2f} {unit}', fontsize=10)
ax_inset.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig("hist_inset_Def_vs_Test.png")
plt.show()

# Histogram with clipping at 90th percentile
# limit = np.percentile(all_delays_scaled, 90)  


# main_region = [d for d in all_delays_scaled if d <= limit]
# outliers = [d for d in all_delays_scaled if d > limit]

# plt.figure(figsize=(10, 6))
# plt.hist(main_region, bins=100, color='blue', edgecolor='black', alpha=0.7)
# plt.xlabel(f'Delay ({unit})')
# plt.ylabel('Count')
# plt.title(f'Histogram of RX-TX Delays (Clipped at {limit} {unit})')
# plt.grid(True, linestyle='--', alpha=0.5)

# # Annotate number of outliers
# plt.annotate(
#     f'Outliers (> {limit} {unit}): {len(outliers)}',
#     xy=(0.98, 0.95), xycoords='axes fraction',
#     ha='right', va='top',
#     fontsize=12, color='red',
#     bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="red", lw=1)
# )

# plt.tight_layout()
# plt.savefig("rx_tx_delay_histogram_clipped.png")


# # Plot outliers separately
# if outliers:
#     plt.figure(figsize=(8, 4))
#     plt.hist(outliers, bins=30, color='red', edgecolor='black', alpha=0.7)
#     plt.xlabel(f'Delay ({unit})')
#     plt.ylabel('Count')
#     plt.title(f'Histogram of RX-TX Delay Outliers (> {limit} {unit})')
#     plt.grid(True, linestyle='--', alpha=0.5)
#     plt.tight_layout()
#     plt.savefig("rx_tx_delay_histogram_outliers.png")
#     plt.show()


# limit = np.percentile(all_delays_wifi_scaled, 90)

# main_region = [d for d in all_delays_wifi_scaled if d <= limit]
# outliers = [d for d in all_delays_wifi_scaled if d > limit]

# fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)

# Main region histogram
# axes[0].hist(main_region, bins=100, color='blue', edgecolor='black', alpha=0.7)
# axes[0].set_xlabel(f'Delay ({unit})')
# axes[0].set_ylabel('Count')
# axes[0].set_title(f'Histogram (≤ {limit} {unit})')
# axes[0].grid(True, linestyle='--', alpha=0.5)
# axes[0].annotate(
#     f'Count: {len(main_region)}',
#     xy=(0.98, 0.95), xycoords='axes fraction',
#     ha='right', va='top',
#     fontsize=12, color='blue',
#     bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="blue", lw=1)
# )

# # Outliers histogram
# axes[1].hist(outliers, bins=30, color='red', edgecolor='black', alpha=0.7)
# axes[1].set_xlabel(f'Delay ({unit})')
# axes[1].set_title(f'Outliers (> {limit} {unit})')
# axes[1].grid(True, linestyle='--', alpha=0.5)
# axes[1].annotate(
#     f'Count: {len(outliers)}',
#     xy=(0.98, 0.95), xycoords='axes fraction',
#     ha='right', va='top',
#     fontsize=12, color='red',
#     bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="red", lw=1)
# )

# plt.suptitle('RX-TX Delay: Delays up to 90th Percentile and Outliers')
# plt.tight_layout(rect=[0, 0.03, 1, 0.95])
# plt.savefig("rx_tx_delay_histogram_clipped_side_by_side.png")
# plt.show()

#Cumulative Distribution Function (CDF) plot

# sorted_delays = np.sort(all_delays_wifi_scaled)
# cdf = np.arange(1, len(sorted_delays) + 1) / len(sorted_delays)

# plt.figure(figsize=(10, 6))
# plt.plot(sorted_delays, cdf, color='blue')
# plt.xlabel(f'Delay ({unit})')
# plt.ylabel('Cumulative Probability')
# plt.title('Cumulative Distribution Function (CDF) of RX-TX Delays')
# plt.grid(True, linestyle='--', alpha=0.5)
# plt.tight_layout()
# plt.savefig("rx_tx_delay_cdf.png")


#Histogram with inset for first transmission vs retransmissions
# main_region = np.percentile(all_delays_wifi_scaled, 90)  # Use the same main region as before

# plt.figure(figsize=(10, 6))
# # Main histogram for both groups
# plt.hist(delays_first_wifi_scaled, bins=100, alpha=0.7, label='First Transmission', color='blue', edgecolor='black')
# plt.hist(delays_retrans_wifi_scaled, bins=100, alpha=0.7, label='Retransmissions', color='orange', edgecolor='black')
# plt.xlabel(f'Delay ({unit})')
# plt.ylabel('Count')
# plt.title('Histogram of Delays: First Transmission vs Retransmissions')
# plt.legend(loc ="lower right")
# plt.grid(True, linestyle='--', alpha=0.5)

# # Inset axes for zoomed-in region
# from mpl_toolkits.axes_grid1.inset_locator import inset_axes

# ax_inset = inset_axes(plt.gca(), width="40%", height="40%", loc='upper right')
# ax_inset.hist(delays_first_wifi_scaled, bins=100, alpha=0.7, label='First Transmission', color='blue', edgecolor='black')
# ax_inset.hist(delays_retrans_wifi_scaled, bins=100, alpha=0.7, label='Retransmissions', color='orange', edgecolor='black')
# ax_inset.set_xlim(0, main_region)
# ax_inset.set_xlabel('')
# ax_inset.set_ylabel('')
# ax_inset.set_title(f'Zoom: 0–{main_region:.2f} {unit}', fontsize=10)
# ax_inset.grid(True, linestyle='--', alpha=0.5)

# plt.tight_layout()
# plt.savefig("first_vs_retrans_histogram_inset.png")
# plt.show()


# # Compute statistics
# mean_delay = np.mean(all_delays_wifi_scaled)
# median_delay = np.median(all_delays_wifi_scaled)
# min_delay = np.min(all_delays_wifi_scaled)
# max_delay = np.max(all_delays_wifi_scaled)
# trans_count_stats = {k: len(v) for k, v in delays_by_count_wifi_scaled.items()}

# # Plot: 3x3 matrix, 7 histograms + 2 info boxes
# retrans_counts = range(1, 8)
# n = 9
# ncols = 3
# nrows = 3

# fig, axes = plt.subplots(nrows, ncols, figsize=(15, 12))
# axes = axes.flatten()

# # Plot histograms for each transmission count
# for idx, count in enumerate(retrans_counts):
#     vals = delays_by_count_wifi_scaled[count]
#     ax = axes[idx]
#     if vals:
#         ax.hist(vals, bins=50, color=plt.cm.viridis((count-1)/6), edgecolor='black', alpha=0.7)
#     ax.set_title(f'Transmission Count {count}')
#     ax.set_xlabel(f'Delay ({unit})')
#     ax.set_ylabel('Count')
#     ax.grid(True, linestyle='--', alpha=0.5)

# # Fill the last two slots with info
# axes[7].axis('off')
# axes[7].text(
#     0.5, 0.5,
#     f"Mean: {mean_delay:.2f} {unit}\n"
#     f"Median: {median_delay:.2f} {unit}\n"
#     f"Min: {min_delay:.2f} {unit}\n"
#     f"Max: {max_delay:.2f} {unit}\n"
#     f"Lost packets: {lost_packets}",
#     ha='center', va='center', fontsize=14, fontweight='bold'
# )

# axes[8].axis('off')
# trans_count_text = "Total number per Transmission Count:\n" + "\n".join(
#     [f"{k}: {v}" for k, v in trans_count_stats.items()]
# )
# axes[8].text(
#     0.5, 0.5,
#     trans_count_text,
#     ha='center', va='center', fontsize=14, fontweight='bold'
# )

# plt.suptitle('Histograms of Delays by Transmission Count (1–7) with Summary Info', fontsize=18)
# plt.tight_layout(rect=[0, 0.03, 1, 0.95])
# plt.savefig("transmission_histogram_matrix_with_info.png")
# plt.show()


# Boxplot of all delays
plt.figure(figsize=(8, 6))
data_to_plot = [all_delays_default_wifi_scaled, all_delays_wifi_scaled]
bp = plt.boxplot(data_to_plot, vert=True, patch_artist=True, showfliers=False, showmeans=True, labels=['Default Wifi', 'Wifi'])

colors = ['blue', 'orange']
for patch, color in zip(bp['boxes'], colors):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)

plt.ylabel(f'Delay ({unit})')
plt.title('Boxplot of RX-TX Delays: Default Wifi vs Wifi')
plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig("rx_tx_delay_boxplot_comparison.png")
plt.show()

# Violin plot
# Remove outliers using the 1.5*IQR rule
# q1 = np.percentile(all_delays_scaled, 25)
# q3 = np.percentile(all_delays_scaled, 75)
# iqr = q3 - q1
# lower = q1 - 1.5 * iqr
# upper = q3 + 1.5 * iqr
# filtered = [x for x in all_delays_scaled if lower <= x <= upper]
# plt.figure(figsize=(8, 6))
# plt.violinplot(filtered, vert=True, showmeans=True, showmedians=True)
# plt.ylabel(f'Delay ({unit})')
# plt.title('Violin Plot of RX-TX Delays')
# plt.grid(True, linestyle='--', alpha=0.5)
# plt.tight_layout()
# plt.savefig("rx_tx_delay_violinplot.png")
# plt.show()
