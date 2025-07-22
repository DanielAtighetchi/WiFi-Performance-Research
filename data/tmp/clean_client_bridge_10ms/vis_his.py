import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

#rx_tstamps = pd.read_csv("../old_logs/02.06_test/lan/receiver_log.csv")
#tx_tstamps = pd.read_csv("../old_logs/02.06_test/lan/sender_log.csv")

#rx_tstamps = pd.read_csv("../hw_timestamps/receiver_log.csv")
#tx_tstamps = pd.read_csv("../hw_timestamps/sender_log.csv")

#rx_tstamps = pd.read_csv("../unicast/receiver_log.csv")
#tx_tstamps = pd.read_csv("../unicast/sender_log.csv")

rx_tstamps = pd.read_csv("./receiver_log.csv")
tx_tstamps = pd.read_csv("./sender_log.csv")


merged = pd.merge(rx_tstamps, tx_tstamps, on="ID", suffixes=('_rx', '_tx'), how='inner')
#print(merged)
delays = []
for row in merged.itertuples():
    rx_time_s = row.Timestamp_s_rx
    rx_time_ns = row.Timestamp_ns_rx
    tx_time_s = row.Timestamp_s_tx
    tx_time_ns = row.Timestamp_ns_tx
    if tx_time_s != 0 and tx_time_ns != 0 and rx_time_s != 0 and rx_time_ns != 0:
        diff_s = rx_time_s - tx_time_s
        diff_ns = rx_time_ns - tx_time_ns
        diff = diff_s + diff_ns * 10**(-9)
        #print(diff)
        delays.append(diff)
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

unit, factor = choose_time_unit(delays)
delays_scaled = [v * factor for v in delays]

#Histogramm
plt.figure(figsize=(20, 12))
plt.hist(delays_scaled, bins=100, color='blue')
plt.title('Histogramm RX-TX Delays')
plt.xlabel(f'Delay in {unit}')
plt.ylabel('Häufigkeit')
plt.tight_layout()
plt.savefig("rx_tx_delay_histogram_new.svg")
print('Histrogramm fertig')
#Lineplot
plt.figure(figsize=(20, 12))
plt.plot(merged['ID'], delays_scaled, linewidth=0.4)
plt.title('Plot RX-TX Delays')
plt.xlabel('Packet ID')
plt.ylabel(f'Delay in {unit}')
plt.tight_layout()
plt.savefig("rx_tx_delay_plot_new.svg")
print('Lineplot fertig')

#Barplot with missing packets highlighted
#min_delay = min(delays_scaled)
#max_delay = max(delays_scaled)
#margin = (max_delay - min_delay) * 0.05  # 5% margin

#all_ids = np.arange(0, 100000)
#id_to_delay = dict(zip(merged['ID'], delays_scaled))
#bar_colors = []
#bar_heights = []
#missing_height = min_delay * -2
#missing_count = 0

#for pid in all_ids:
#    if pid in id_to_delay:
#        bar_heights.append(id_to_delay[pid])
#        bar_colors.append('blue')
#    else:
#        bar_heights.append(missing_height) 
#        bar_colors.append('red')
#        missing_count += 1

#plt.figure(figsize=(20, 12))
#plt.bar(all_ids, bar_heights, color=bar_colors, width=0.8)
#plt.title('Bar Chart RX-TX Delays')
#plt.xlabel('Packet ID')
#plt.ylabel(f'Delay in {unit}')
#plt.ylim(min_delay - margin, max_delay + margin)
#if missing_count > 0:
#    blue_patch = mpatches.Patch(color='blue', label='Received Packet')
#    red_patch = mpatches.Patch(color='red', label='Missing Packet')
#    plt.legend(handles=[blue_patch, red_patch], loc="upper right")
#plt.tight_layout()
#plt.savefig("rx_tx_delay_bar.svg")
#print('Barplot fertig')

# Boxplot
plt.figure(figsize=(20,12))
plt.boxplot(delays_scaled, showfliers=False, whis=[0,100], showmeans=True)
plt.ylabel(f'Delay in {unit}')
plt.savefig("rx_tx_delay_boxplot.svg")
print('Boxplot fertig')
