import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.axes_grid1.inset_locator import inset_axes

# === Function: Load logs and compute delays ===
def compute_delays(rx_path, tx_path):
    rx = pd.read_csv(rx_path)
    tx = pd.read_csv(tx_path)
    merged = pd.merge(rx, tx, on="ID", suffixes=('_rx', '_tx'), how='inner')

    delays = []
    for row in merged.itertuples():
        rx_s = row.Timestamp_s_rx
        rx_ns = row.Timestamp_ns_rx
        tx_s = row.Timestamp_s_tx
        tx_ns = row.Timestamp_ns_tx

        if all([rx_s, rx_ns, tx_s, tx_ns]):
            delay = (rx_s - tx_s) + (rx_ns - tx_ns) * 1e-9
            delays.append(delay)
    return delays

# === Function: Choose appropriate time unit ===
def choose_time_unit(all_delays):
    max_val = max(abs(np.min(all_delays)), abs(np.max(all_delays)))
    if max_val >= 1:
        return "s", 1
    elif max_val >= 1e-3:
        return "ms", 1e3
    elif max_val >= 1e-6:
        return "μs", 1e6
    else:
        return "ns", 1e9

# === Function: Compute lost packets ===
def count_lost_packets(rx_path, tx_path):
    rx = pd.read_csv(rx_path)
    tx = pd.read_csv(tx_path)
    sent = len(tx)
    received = len(pd.merge(rx, tx, on="ID", how='inner'))  # count successfully matched
    lost = sent - received
    return lost, sent, received

# === File paths ===
rx_close = "receiver_log_close_b.csv"
tx_close = "sender_log_close_b.csv"

rx_mid = "receiver_log_mid_b.csv"
tx_mid = "sender_log_mid_b.csv"

rx_far = "receiver_log_far_b.csv"
tx_far = "sender_log_far_b.csv"

# === Compute delays for each scenario ===
delays_close = compute_delays(rx_close, tx_close)
delays_mid = compute_delays(rx_mid, tx_mid)
delays_far = compute_delays(rx_far, tx_far)

# === Compute lost packets ===
lost_close, sent_close, recv_close = count_lost_packets(rx_close, tx_close)
lost_mid, sent_mid, recv_mid = count_lost_packets(rx_mid, tx_mid)
lost_far, sent_far, recv_far = count_lost_packets(rx_far, tx_far)

# === Choose scaling unit ===
all_delays_combined = delays_close + delays_mid + delays_far
unit, factor = choose_time_unit(all_delays_combined)

# === Scale delays ===
delays_close_scaled = [d * factor for d in delays_close]
delays_mid_scaled = [d * factor for d in delays_mid]
delays_far_scaled = [d * factor for d in delays_far]

# === Plot: Boxplot with Inset Zoom ===
fig, ax = plt.subplots(figsize=(10, 6))
data_to_plot = [delays_close_scaled, delays_mid_scaled, delays_far_scaled]
labels = ["Close", "Mid", "Far"]
colors = ['green', 'orange', 'red']

# Main boxplot
box = ax.boxplot(data_to_plot, vert=True, patch_artist=True, showfliers=False, showmeans=True, labels=labels)
for patch, color in zip(box['boxes'], colors):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)

ax.set_ylabel(f"Delay ({unit})")
ax.set_title("RX-TX Delay Comparison Unicast_B: Close vs Mid vs Far")
ax.grid(True, linestyle='--', alpha=0.5)

# Inset: Zoomed view from 0 to 2.25
ax_inset = inset_axes(ax, width="40%", height="40%", loc='upper right')
box_inset = ax_inset.boxplot(data_to_plot, vert=True, patch_artist=True, showfliers=False, showmeans=True, labels=labels)
for patch, color in zip(box_inset['boxes'], colors):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)
ax_inset.set_ylim(0, 2.25)
ax_inset.set_title(f"Zoom: 0–2.25 {unit}", fontsize=10)
ax_inset.tick_params(axis='x', labelrotation=45)
ax_inset.grid(True, linestyle='--', alpha=0.5)

plt.tight_layout()
plt.savefig("delay_comparison_boxplot_with_inset.png")
plt.show()

# === Plot: Bar Chart for Lost Packets ===
plt.figure(figsize=(8, 5))
positions = ['Close', 'Mid', 'Far']
lost_counts = [lost_close, lost_mid, lost_far]

bars = plt.bar(positions, lost_counts, color=colors, edgecolor='black', alpha=0.7)
plt.ylabel("Number of Lost Packets")
plt.title("Packet Loss Comparison Unicast_B: Close vs Mid vs Far")
plt.grid(axis='y', linestyle='--', alpha=0.5)

# Annotate exact numbers
for bar, count in zip(bars, lost_counts):
    height = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, height + 1, str(count),
             ha='center', va='bottom', fontsize=11)

plt.tight_layout()
plt.savefig("packet_loss_comparison.png")
plt.show()
