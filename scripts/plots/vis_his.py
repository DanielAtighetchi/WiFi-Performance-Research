import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

#rx_tstamps = pd.read_csv("../old_logs/02.06_test/wifi/receiver_log.csv")
#tx_tstamps = pd.read_csv("../old_logs/02.06_test/wifi/sender_log.csv")

rx_tstamps = pd.read_csv("../hw_timestamps/receiver_log.csv")
tx_tstamps = pd.read_csv("../hw_timestamps/sender_log.csv")

merged = pd.merge(rx_tstamps, tx_tstamps, on="ID", suffixes=('_rx', '_tx'), how='inner')
#print(merged)
delays_us = []
for row in merged.itertuples():
    rx_time_s = row.Timestamp_s_rx
    rx_time_ns = row.Timestamp_ns_rx
    tx_time_s = row.Timestamp_s_tx
    tx_time_ns = row.Timestamp_ns_tx
    if tx_time_s != 0 and tx_time_ns != 0 and rx_time_s != 0 and rx_time_ns != 0:
        diff_s = rx_time_s - tx_time_s
        diff_ns = rx_time_ns - tx_time_ns
        diff = diff_s + diff_ns * 10**(-9)
        print(diff)
        delays_us.append(diff)
    else:
        print(f"Skipping packet {row.packet_id} due to zero timestamp: RX={rx_time}, TX={tx_time}")
        continue  
plt.figure(figsize=(10, 6))
plt.hist(delays_us, bins=20, color='blue')
plt.title('Histogramm RX-TX Delays')
plt.xlabel('Delay in Sekunden')
plt.ylabel('Häufigkeit')
plt.tight_layout()
plt.savefig("rx_tx_delay_histogram.png")

plt.figure(figsize=(10, 6))
plt.plot(merged['ID'], delays_us)
plt.title('Plot RX-TX Delays')
plt.xlabel('Packet ID')
plt.ylabel('Delay in Sekunden')
plt.tight_layout()
plt.savefig("rx_tx_delay_plot.png")
