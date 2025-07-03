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
    received = len(pd.merge(rx, tx, on="ID", how='inner'))  # count successfully matched
    lost = sent - received
    return lost, sent, received

# === File paths ===
rx_normal = "receiver_log_mid_g_standardpayload.csv"
tx_normal = "sender_log_mid_g_standardpayload.csv"

rx_big = "receiver_log_mid_g_bigpayload.csv"
tx_big = "sender_log_mid_g_bigpayload.csv"

# === Compute delays for each scenario ===
delays_normal = compute_delays(rx_normal, tx_normal)
delays_big = compute_delays(rx_big, tx_big)

# === Compute lost packets ===
lost_normal, sent_normal, recv_normal = count_lost_packets(rx_normal, tx_normal)
lost_big, sent_big, recv_big = count_lost_packets(rx_big, tx_big)

# === Choose scaling unit ===
all_delays_combined = delays_normal + delays_big
unit, factor = choose_time_unit(all_delays_combined)

# === Scale delays ===
delays_normal_scaled = [d * factor for d in delays_normal]
delays_big_scaled = [d * factor for d in delays_big]

# === Plot: Boxplot for Delay Comparison ===
plt.figure(figsize=(8, 6))
data_to_plot = [delays_normal_scaled, delays_big_scaled]
labels = ["Normal Payload", "Big Payload"]

box = plt.boxplot(data_to_plot, vert=True, patch_artist=True, showfliers=False, showmeans=True, labels=labels)

colors = ['skyblue', 'orange']
for patch, color in zip(box['boxes'], colors):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)

plt.ylabel(f"Delay ({unit})")
plt.title("RX-TX Delay Comparison: Normal vs Big Payload")
plt.grid(True, linestyle='--', alpha=0.5)
plt.tight_layout()
plt.savefig("delay_comparison_payloads_boxplot.png")
plt.show()

# === Plot: Bar Chart for Lost Packets ===
plt.figure(figsize=(6, 5))
positions = ["Normal Payload", "Big Payload"]
lost_counts = [lost_normal, lost_big]

bars = plt.bar(positions, lost_counts, color=['skyblue', 'orange'], edgecolor='black', alpha=0.7)
plt.ylabel("Number of Lost Packets")
plt.title("Packet Loss Comparison: Normal vs Big Payload")
plt.grid(axis='y', linestyle='--', alpha=0.5)

# Annotate exact numbers
for bar, count in zip(bars, lost_counts):
    height = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, height + 1, str(count),
             ha='center', va='bottom', fontsize=11)

plt.tight_layout()
plt.savefig("packet_loss_comparison_payloads.png")
plt.show()
