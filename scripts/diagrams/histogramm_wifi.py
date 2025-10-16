from scripts.utils.data import *
import matplotlib.pyplot as plt
import numpy as np

path_prefix = '../../data'
pcap_path_prefix = '../../data_wireshark'
frequency = '5GHz'
path = '2m'
type = 'distance'

print("Loading WiFi distance data...")

merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=frequency, path=path, pcap_path_prefix=pcap_path_prefix)

dfs = {path: merged}


unit, factor, max_val = choose_time_unit_and_max(dfs)


fig, ax = plt.subplots(1, 1, figsize=(12, 8))


delay_values = merged['delay'] * factor


counts, bins, patches = ax.hist(delay_values, bins=50, alpha=0.8, color='#66c2a5', edgecolor='black', linewidth=0.5)

ax.set_xlabel(f'Latency ({unit})', fontsize=12, fontweight='bold')
ax.set_ylabel('Number of Packets', fontsize=12, fontweight='bold')
# ax.set_title(f'Distribution of Latency at 2m Distance in 5GHz WiFi Network', fontsize=14, fontweight='bold')

ax.grid(True, alpha=0.3)

median_delay = np.median(delay_values)
ax.axvline(median_delay, color='red', linestyle='--', linewidth=2, label=f'Median: {median_delay:.2f} {unit}')


ax.legend(loc='upper right', frameon=True, shadow=True, fontsize=14)

plt.tight_layout()

import os
os.makedirs('plots/distance', exist_ok=True)


fig.savefig('plots/distance/wifi_histogram_2m_5GHz.pdf')
print('Saved plots/distance/wifi_histogram_2m_5GHz.pdf')


plt.show()