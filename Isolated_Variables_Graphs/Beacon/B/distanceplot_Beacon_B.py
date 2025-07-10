import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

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
    received = len(pd.merge(rx, tx, on="ID", how='inner'))
    lost = sent - received
    return lost, sent, received

# === File paths ===
rx_10ms = "receiver_log_beacon10.csv"
tx_10ms = "sender_log_beacon10.csv"

rx_100ms = "receiver_log_beacon100.csv"
tx_100ms = "sender_log_beacon100.csv"

rx_65535ms = "receiver_log_beacon65535.csv"
tx_65535ms = "sender_log_beacon65535.csv"

# === Compute delays for each beacon interval ===
delays_10ms = compute_delays(rx_10ms, tx_10ms)
delays_100ms = compute_delays(rx_100ms, tx_100ms)
delays_65535ms = compute_delays(rx_65535ms, tx_65535ms)

# === Compute lost packets for each ===
lost_10ms, sent_10ms, recv_10ms = count_lost_packets(rx_10ms, tx_10ms)
lost_100ms, sent_100ms, recv_100ms = count_lost_packets(rx_100ms, tx_100ms)
lost_65535ms, sent_65535ms, recv_65535ms = count_lost_packets(rx_65535ms, tx_65535ms)

# === Choose scaling unit for delays ===
all_delays_combined = delays_10ms + delays_100ms + delays_65535ms
unit, factor = choose_time_unit(all_delays_combined)

# === Scale delays ===
delays_10ms_scaled = [d * factor for d in delays_10ms]
delays_100ms_scaled = [d * factor for d in delays_100ms]
delays_65535ms_scaled = [d * factor for d in delays_65535ms]

# === Plot: Boxplot for Delay Comparison ===
plt.figure(figsize=(10, 6))
data_to_plot = [delays_10ms_scaled, delays_100ms_scaled, delays_65535ms_scaled]
labels = ["10 ms", "100 ms", "65535 ms"]

box = plt.boxplot(data_to_plot, vert=True, patch_artist=True, showfliers=False, showmeans=True, labels=labels)

colors = ['green', 'orange', 'red']
for patch, color in zip(box['boxes'], colors):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)

plt.ylabel(f"Delay ({unit})")
plt.title("RX-TX Delay Comparison by Beacon Interval B")
plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig("delay_comparison_beacons_boxplot.png")
plt.show()

# === Plot: Bar Chart for Lost Packets ===
plt.figure(figsize=(8, 5))
positions = ["10 ms", "100 ms", "65535 ms"]
lost_counts = [lost_10ms, lost_100ms, lost_65535ms]

bars = plt.bar(positions, lost_counts, color=['green', 'orange', 'red'], edgecolor='black', alpha=0.7)
plt.ylabel("Number of Lost Packets")
plt.title("Packet Loss Comparison by Beacon Interval B")
plt.grid(axis='y', linestyle='--', alpha=0.5)

# Annotate values
for bar, count in zip(bars, lost_counts):
    height = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, height + 1, str(count),
             ha='center', va='bottom', fontsize=11)

plt.tight_layout()
plt.savefig("packet_loss_comparison_beacons.png")
plt.show()