import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

paths = ['1000', '10000', '50000', '100000', '1000000']
delays_plot = []

# Times
for path in paths:
    rx_tstamps = pd.read_csv(f"./{path}/receiver_log.csv")
    tx_tstamps = pd.read_csv(f"./{path}/sender_log.csv")

    merged = pd.merge(rx_tstamps, tx_tstamps, on="ID", suffixes=('_rx', '_tx'), how='inner')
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

    delays_plot.append(delays_scaled)

# Missing Packets
num_send_packets = [1000, 10000, 50000, 100000, 1000000]
missing_packets = []
for i in range(len(delays_plot)):
    missing_packet = (num_send_packets[i] - len(delays_plot[i])) / num_send_packets[i]
    missing_packets.append(missing_packet * 100)

# Plot
colors = ['lightblue', 'lightblue', 'lightblue', 'wheat', 'lightblue']
fig, axs = plt.subplots(2,1,figsize=(20,12), height_ratios=[5,3])

# Boxplot
bplot = axs[0].boxplot(delays_plot, vert=True, patch_artist=True, showfliers=True, showmeans=False, tick_labels=paths)

# fill with colors
for patch, color in zip(bplot['boxes'], colors):
    patch.set_facecolor(color)

axs[0].set_ylabel(f'Delay in {unit}')
axs[0].set_title('Delays for different Packet Numbers')

# Plot missing Packets
axs[1].bar(paths, missing_packets, color=colors, width=0.4, edgecolor='black')
axs[1].set_ylabel(f'Missed Packets [%]')
axs[1].set_title('Missing Packets for different Packet Numbers [%]')

fig.savefig("delays_packet_number_fliers.svg")

print('Plot fertig')
