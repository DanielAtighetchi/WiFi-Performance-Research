import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


rx_tstamps = pd.read_csv("receiver_log_far_g_beacon10.csv")
tx_tstamps = pd.read_csv("sender_log_far_g_beacon10.csv")
trans_count = pd.read_csv("packet_counts_25.06_wifi_far_g_beacon10.csv")

#rx_tstamps = pd.read_csv("../old_logs/02.06_test/lan/receiver_log.csv")
#tx_tstamps = pd.read_csv("../old_logs/02.06_test/lan/sender_log.csv")

merged = pd.merge(rx_tstamps, tx_tstamps, on="ID", suffixes=('_rx', '_tx'), how='inner')
merged = pd.merge(merged, trans_count, on="ID", how='inner')

number_of_packets = len(merged)
print(f"Number of packets: {number_of_packets}")
lost_packets = 100000 - number_of_packets
print(f"Number of lost packets: {lost_packets}")

delays_by_count = {count: [] for count in range(1, 8)}
all_delays = []
delays_first = []
delays_retrans = []
highest_retrans_count = merged['Transmis_Count'].max()
lowest_retrans_count = merged['Transmis_Count'].min()
print(f"Lowest retransmission count: {lowest_retrans_count}")
print(f"Highest retransmission count: {highest_retrans_count}")
zero_count = merged[merged['Transmis_Count'] == 0]
print(f"Number of IDs with zero transmission count: {len(zero_count)}")


for row in merged.itertuples():
    rx_time_s = row.Timestamp_s_rx
    rx_time_ns = row.Timestamp_ns_rx
    tx_time_s = row.Timestamp_s_tx
    tx_time_ns = row.Timestamp_ns_tx
    count = row.Transmis_Count
    if tx_time_s != 0 and tx_time_ns != 0 and rx_time_s != 0 and rx_time_ns != 0:
        diff_s = rx_time_s - tx_time_s
        diff_ns = rx_time_ns - tx_time_ns
        diff = diff_s + diff_ns * 10**(-9)
        if count == 0:
            delays_by_count[1].append(diff)  # Treat count 0 as first transmission
        else:
            delays_by_count[count].append(diff)
        all_delays.append(diff)
    else:
        print(f"Skipping packet {row.ID} due to zero timestamp")
        continue
    if count <= 1:
        delays_first.append(diff)
    else:
        delays_retrans.append(diff)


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
delays_by_count_scaled = {count: [v * factor for v in vals] for count, vals in delays_by_count.items()}
delays_first_scaled = [v * factor for v in delays_first]
delays_retrans_scaled = [v * factor for v in delays_retrans]
all_delays_scaled = [v * factor for v in all_delays]
print(f"Max delay: {max(all_delays_scaled)} {unit}")


# Histogram of first transmissions vs retransmissions
plt.figure(figsize=(10, 6))
plt.hist(delays_first_scaled, bins=100, alpha=0.7, label='First Transmission', color='blue', edgecolor='black')
plt.hist(delays_retrans_scaled, bins=100, alpha=0.7, label='Retransmissions', color='orange', edgecolor='black')
plt.xlabel(f'Delay ({unit})')
plt.ylabel('Count')
plt.title('Histogram of Delays: First Transmission vs Retransmissions')
plt.legend()
plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig("Retrans_vs_First_hist.png")


#Histogramm
# plt.figure(figsize=(10, 6))
# plt.hist(all_delays_scaled, bins=100, color='blue')
# plt.title('Histogramm RX-TX Delays')
# plt.xlabel(f'Delay in {unit}')
# plt.ylabel('Häufigkeit')
# plt.tight_layout()
# plt.savefig("rx_tx_delay_histogram_new.png")

# Histogram of delays split by transmission count
# plt.figure(figsize=(10, 6))
# colors = plt.cm.viridis(np.linspace(0, 1, len(delays_by_count_scaled)))

# for (count, vals), color in zip(delays_by_count_scaled.items(), colors):
#     if vals:  
#         plt.hist(vals, bins=100, alpha=0.6, label=f'Transmission Count {count}', color=color, edgecolor='black')

# plt.xlabel(f'Delay ({unit})')
# plt.ylabel('Count')
# plt.title('Histogram of Delays by Transmission Count')
# plt.legend()
# plt.grid(True, linestyle='--', alpha=0.5)
# plt.tight_layout()
# plt.savefig("delays_by_transmission_count_hist.png")

# Histogram with logarithmic x-axis
plt.figure(figsize=(10, 6))
plt.hist(all_delays_scaled, bins=100, color='blue', edgecolor='black', alpha=0.7)
plt.xscale('log')
plt.xlabel(f'Delay ({unit}) [log scale]')
plt.ylabel('Count')
plt.title('Histogram of RX-TX Delays (Logarithmic X-Axis)')
plt.grid(True, which='both', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig("rx_tx_delay_histogram_logx.png")


# Histogram with inset for zoomed-in region
main_region = np.percentile(all_delays_scaled, 90)

plt.figure(figsize=(10, 6))
# Main histogram
plt.hist(all_delays_scaled, bins=100, color='blue', edgecolor='black', alpha=0.7)
plt.xlabel(f'Delay ({unit})')
plt.ylabel('Count')
plt.title('Histogram of RX-TX Delays with Zoomed-In Inset')
plt.grid(True, linestyle='--', alpha=0.5)

# Inset axes for zoomed-in region
from mpl_toolkits.axes_grid1.inset_locator import inset_axes

ax_inset = inset_axes(plt.gca(), width="40%", height="40%", loc='upper right')
ax_inset.hist(all_delays_scaled, bins=100, color='blue', edgecolor='black', alpha=0.7)
ax_inset.set_xlim(0, main_region)
ax_inset.set_xlabel('')
ax_inset.set_ylabel('')
ax_inset.set_title(f'Zoom: 0–{main_region:.2f} {unit}', fontsize=10)
ax_inset.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig("rx_tx_delay_histogram_inset.png")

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


limit = np.percentile(all_delays_scaled, 90)

main_region = [d for d in all_delays_scaled if d <= limit]
outliers = [d for d in all_delays_scaled if d > limit]

fig, axes = plt.subplots(1, 2, figsize=(14, 6), sharey=True)

# Main region histogram
axes[0].hist(main_region, bins=100, color='blue', edgecolor='black', alpha=0.7)
axes[0].set_xlabel(f'Delay ({unit})')
axes[0].set_ylabel('Count')
axes[0].set_title(f'Histogram (≤ {limit} {unit})')
axes[0].grid(True, linestyle='--', alpha=0.5)
axes[0].annotate(
    f'Count: {len(main_region)}',
    xy=(0.98, 0.95), xycoords='axes fraction',
    ha='right', va='top',
    fontsize=12, color='blue',
    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="blue", lw=1)
)

# Outliers histogram
axes[1].hist(outliers, bins=30, color='red', edgecolor='black', alpha=0.7)
axes[1].set_xlabel(f'Delay ({unit})')
axes[1].set_title(f'Outliers (> {limit} {unit})')
axes[1].grid(True, linestyle='--', alpha=0.5)
axes[1].annotate(
    f'Count: {len(outliers)}',
    xy=(0.98, 0.95), xycoords='axes fraction',
    ha='right', va='top',
    fontsize=12, color='red',
    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="red", lw=1)
)

plt.suptitle('RX-TX Delay: Delays up to 90th Percentile and Outliers')
plt.tight_layout(rect=[0, 0.03, 1, 0.95])
plt.savefig("rx_tx_delay_histogram_clipped_side_by_side.png")
plt.show()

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


#Histogram with inset for first transmission vs retransmissions
main_region = np.percentile(all_delays_scaled, 90)  # Use the same main region as before

plt.figure(figsize=(10, 6))
# Main histogram for both groups
plt.hist(delays_first_scaled, bins=100, alpha=0.7, label='First Transmission', color='blue', edgecolor='black')
plt.hist(delays_retrans_scaled, bins=100, alpha=0.7, label='Retransmissions', color='orange', edgecolor='black')
plt.xlabel(f'Delay ({unit})')
plt.ylabel('Count')
plt.title('Histogram of Delays: First Transmission vs Retransmissions')
plt.legend(loc ="lower right")
plt.grid(True, linestyle='--', alpha=0.5)

# Inset axes for zoomed-in region
from mpl_toolkits.axes_grid1.inset_locator import inset_axes

ax_inset = inset_axes(plt.gca(), width="40%", height="40%", loc='upper right')
ax_inset.hist(delays_first_scaled, bins=100, alpha=0.7, label='First Transmission', color='blue', edgecolor='black')
ax_inset.hist(delays_retrans_scaled, bins=100, alpha=0.7, label='Retransmissions', color='orange', edgecolor='black')
ax_inset.set_xlim(0, main_region)
ax_inset.set_xlabel('')
ax_inset.set_ylabel('')
ax_inset.set_title(f'Zoom: 0–{main_region:.2f} {unit}', fontsize=10)
ax_inset.grid(True, linestyle='--', alpha=0.5)

plt.tight_layout()
plt.savefig("first_vs_retrans_histogram_inset.png")
plt.show()



#Histogram with inset for retransmission counts 1 to 7

# retrans_counts = range(1, 8)
# colors = plt.cm.viridis(np.linspace(0, 1, len(retrans_counts)))
# labels = [f'Transmission Count {count}' for count in retrans_counts]
# data = [delays_by_count_scaled[count] for count in retrans_counts if delays_by_count_scaled[count]]

# # Flatten all retransmission delays for percentile calculation
# all_retrans_delays = [delay for sublist in data for delay in sublist]
# main_region_max = np.percentile(all_retrans_delays, 90) if all_retrans_delays else 1

# plt.figure(figsize=(10, 6))
# # Main histogram for each retransmission count
# for vals, color, label in zip(data, colors, labels):
#     if vals:
#         plt.hist(vals, bins=100, alpha=0.6, label=label, color=color, edgecolor='black')

# plt.xlabel(f'Delay ({unit})')
# plt.ylabel('Count')
# plt.title('Histogram of Delays by Retransmission Count (with Inset)')
# plt.legend(loc='lower right')
# plt.grid(True, linestyle='--', alpha=0.5)

# # Inset axes for zoomed-in region
# from mpl_toolkits.axes_grid1.inset_locator import inset_axes

# ax_inset = inset_axes(plt.gca(), width="40%", height="40%", loc='upper right')
# for vals, color, label in zip(data, colors, labels):
#     if vals:
#         ax_inset.hist(vals, bins=100, alpha=0.6, label=label, color=color, edgecolor='black')
# ax_inset.set_xlim(0, main_region_max)
# ax_inset.set_xlabel('')
# ax_inset.set_ylabel('')
# ax_inset.set_title(f'Zoom: 0–{main_region_max:.2f} {unit}', fontsize=10)
# ax_inset.grid(True, linestyle='--', alpha=0.5)

# plt.tight_layout()
# plt.savefig("retransmission_counts_histogram_inset.png")
# plt.show()


# Matrix of histograms for transmission counts 1 to 7
# retrans_counts = range(1, 8)
# n = len(retrans_counts)
# ncols = 3
# nrows = int(np.ceil(n / ncols))

# fig, axes = plt.subplots(nrows, ncols, figsize=(15, 10))
# axes = axes.flatten()

# for idx, count in enumerate(retrans_counts):
#     vals = delays_by_count_scaled[count]
#     ax = axes[idx]
#     if vals:
#         ax.hist(vals, bins=50, color=plt.cm.viridis((count-1)/(n-1)), edgecolor='black', alpha=0.7)
#         ax.set_xlim(0, max(all_delays_scaled))  # X-axis scaled to data
#         ax.set_ylim(0, max(np.histogram(vals, bins=50)[0]) * 1.1)  # Y-axis scaled to data
#     ax.set_title(f'Transmission Count {count}')
#     ax.set_xlabel(f'Delay ({unit})')
#     ax.set_ylabel('Count')
#     ax.grid(True, linestyle='--', alpha=0.5)

# # Hide any unused subplots
# for idx in range(n, len(axes)):
#     axes[idx].axis('off')

# plt.suptitle('Histograms of Delays by Transmission Count (1–7)', fontsize=16)
# plt.tight_layout(rect=[0, 0.03, 1, 0.95])
# plt.savefig("transmission_histogram_matrix.png")

# Compute statistics
mean_delay = np.mean(all_delays_scaled)
median_delay = np.median(all_delays_scaled)
min_delay = np.min(all_delays_scaled)
max_delay = np.max(all_delays_scaled)
trans_count_stats = {k: len(v) for k, v in delays_by_count_scaled.items()}

# Plot: 3x3 matrix, 7 histograms + 2 info boxes
retrans_counts = range(1, 8)
n = 9
ncols = 3
nrows = 3

fig, axes = plt.subplots(nrows, ncols, figsize=(15, 12))
axes = axes.flatten()

# Plot histograms for each transmission count
for idx, count in enumerate(retrans_counts):
    vals = delays_by_count_scaled[count]
    ax = axes[idx]
    if vals:
        ax.hist(vals, bins=50, color=plt.cm.viridis((count-1)/6), edgecolor='black', alpha=0.7)
    ax.set_title(f'Transmission Count {count}')
    ax.set_xlabel(f'Delay ({unit})')
    ax.set_ylabel('Count')
    ax.grid(True, linestyle='--', alpha=0.5)

# Fill the last two slots with info
axes[7].axis('off')
axes[7].text(
    0.5, 0.5,
    f"Mean: {mean_delay:.2f} {unit}\n"
    f"Median: {median_delay:.2f} {unit}\n"
    f"Min: {min_delay:.2f} {unit}\n"
    f"Max: {max_delay:.2f} {unit}\n"
    f"Lost packets: {lost_packets}",
    ha='center', va='center', fontsize=14, fontweight='bold'
)

axes[8].axis('off')
trans_count_text = "Total number per Transmission Count:\n" + "\n".join(
    [f"{k}: {v}" for k, v in trans_count_stats.items()]
)
axes[8].text(
    0.5, 0.5,
    trans_count_text,
    ha='center', va='center', fontsize=14, fontweight='bold'
)

plt.suptitle('Histograms of Delays by Transmission Count (1–7) with Summary Info', fontsize=18)
plt.tight_layout(rect=[0, 0.03, 1, 0.95])
plt.savefig("transmission_histogram_matrix_with_info.png")
plt.show()


# Boxplot of all delays
plt.figure(figsize=(8, 6))
plt.boxplot(all_delays_scaled, vert=True, patch_artist=True, boxprops=dict(facecolor='skyblue'), showfliers=False, showmeans=True)
plt.ylabel(f'Delay ({unit})')
plt.title('Boxplot of RX-TX Delays')
plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig("rx_tx_delay_boxplot.png")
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