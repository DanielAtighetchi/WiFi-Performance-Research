import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from scipy.stats import gaussian_kde

paths = ['1m', '2.5m', '5m', '10m']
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


# Plot
colors = ['lightblue', 'wheat', 'lightblue', 'lightblue']
plt.figure(figsize=(20,12))


filter_size = 1000

for d in range(len(delays_plot)):
    smoothed_data = []
    data = delays_plot[d]
    for i in range(0, len(data)-filter_size, int(filter_size/10)):
        value = 0
        for j in range(filter_size):
            value += data[i+j]
        smoothed_data.append(value / filter_size)

    plt.plot(smoothed_data, linewidth=0.4, label=paths[d])
    print(f'finished {paths[d]}')
plt.legend()
plt.title('Delays for Different Distances')
plt.xlabel('Packet ID')
plt.ylabel(f'Delay in {unit}')
plt.savefig("delays_distances_second_script_2.svg")

print('Plot fertig')
