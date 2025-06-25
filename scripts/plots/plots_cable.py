import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

rx_tstamps = pd.read_csv("receiver_log_cable.csv")
tx_tstamps = pd.read_csv("sender_log_cable.csv")



merged = pd.merge(rx_tstamps, tx_tstamps, on="ID", suffixes=('_rx', '_tx'), how='inner')


number_of_packets = len(merged)
print(f"Number of packets: {number_of_packets}")
lost_packets = 100000 - number_of_packets
print(f"Number of lost packets: {lost_packets}")
all_delays = []

for row in merged.itertuples():
    rx_time_s = row.Timestamp_s_rx
    rx_time_ns = row.Timestamp_ns_rx
    tx_time_s = row.Timestamp_s_tx
    tx_time_ns = row.Timestamp_ns_tx
    if tx_time_s != 0 and tx_time_ns != 0 and rx_time_s != 0 and rx_time_ns != 0:
        diff_s = rx_time_s - tx_time_s
        diff_ns = rx_time_ns - tx_time_ns
        diff = diff_s + diff_ns * 10**(-9)
        all_delays.append(diff)
    else:
        print(f"Skipping packet {row.packet_id} due to zero timestamp")
        continue  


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

unit, factor = choose_time_unit(all_delays)
all_delays_scaled = [v * factor for v in all_delays]
print(f"Max delay: {max(all_delays_scaled)} {unit}")

# Compute statistics
mean_delay = np.mean(all_delays_scaled)
median_delay = np.median(all_delays_scaled)
min_delay = np.min(all_delays_scaled)
max_delay = np.max(all_delays_scaled)

# Plotting the histogram with statistics
fig, axes = plt.subplots(1, 2, figsize=(14, 6), gridspec_kw={'width_ratios': [2, 1]})

# Histogram
axes[0].hist(all_delays_scaled, bins=100, color='blue', edgecolor='black', alpha=0.7)
axes[0].set_xlabel(f'Delay ({unit})')
axes[0].set_ylabel('Count')
axes[0].set_title('Histogram of RX-TX Delays')
axes[0].grid(True, linestyle='--', alpha=0.5)

# Statistics text
axes[1].axis('off')
stats_text = (
    f"Mean: {mean_delay:.2f} {unit}\n"
    f"Median: {median_delay:.2f} {unit}\n"
    f"Min: {min_delay:.2f} {unit}\n"
    f"Max: {max_delay:.2f} {unit}\n"
    f"Lost packets: {lost_packets}"
)
axes[1].text(0.5, 0.5, stats_text, ha='center', va='center', fontsize=16, fontweight='bold')

plt.tight_layout()
plt.savefig("histogram_with_stats.png")
plt.show()



# Histogram with logarithmic x-axis
# plt.figure(figsize=(10, 6))
# plt.hist(all_delays_scaled, bins=100, color='blue', edgecolor='black', alpha=0.7)
# plt.xscale('log')
# plt.xlabel(f'Delay ({unit}) [log scale]')
# plt.ylabel('Count')
# plt.title('Histogram of RX-TX Delays (Logarithmic X-Axis)')
# plt.grid(True, which='both', linestyle='--', alpha=0.5)
# plt.tight_layout()
# plt.savefig("rx_tx_delay_histogram_logx.png")


# Histogram with inset for zoomed-in region
# main_region = np.percentile(all_delays_scaled, 90)

# plt.figure(figsize=(10, 6))
# # Main histogram
# plt.hist(all_delays_scaled, bins=100, color='blue', edgecolor='black', alpha=0.7)
# plt.xlabel(f'Delay ({unit})')
# plt.ylabel('Count')
# plt.title('Histogram of RX-TX Delays with Zoomed-In Inset')
# plt.grid(True, linestyle='--', alpha=0.5)

# # Inset axes for zoomed-in region
# from mpl_toolkits.axes_grid1.inset_locator import inset_axes

# ax_inset = inset_axes(plt.gca(), width="40%", height="40%", loc='upper right')
# ax_inset.hist(all_delays_scaled, bins=100, color='blue', edgecolor='black', alpha=0.7)
# ax_inset.set_xlim(0, main_region)
# ax_inset.set_xlabel('')
# ax_inset.set_ylabel('')
# ax_inset.set_title(f'Zoom: 0–{main_region:.2f} {unit}', fontsize=10)
# ax_inset.grid(True, linestyle='--', alpha=0.5)
# plt.tight_layout()
# plt.savefig("rx_tx_delay_histogram_inset.png")



# limit = np.percentile(all_delays_scaled, 90)

# main_region = [d for d in all_delays_scaled if d <= limit]
# outliers = [d for d in all_delays_scaled if d > limit]

# fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)

# # Main region histogram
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

sorted_delays = np.sort(all_delays_scaled)
cdf = np.arange(1, len(sorted_delays) + 1) / len(sorted_delays)

plt.figure(figsize=(10, 6))
plt.plot(sorted_delays, cdf, color='blue')
plt.xlabel(f'Delay ({unit})')
plt.ylabel('Cumulative Probability')
plt.title('Cumulative Distribution Function (CDF) of RX-TX Delays')
plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig("rx_tx_delay_cdf.png")


# Boxplot of all delays
plt.figure(figsize=(8, 6))
plt.boxplot(all_delays_scaled, vert=True, patch_artist=True, boxprops=dict(facecolor='skyblue'), showfliers=False, showmeans=True)
plt.ylabel(f'Delay ({unit})')
plt.title('Boxplot of RX-TX Delays')
plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig("rx_tx_delay_boxplot.png")
plt.show()

