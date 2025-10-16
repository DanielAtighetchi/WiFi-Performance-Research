from scripts.utils.data import *
import matplotlib.pyplot as plt
import numpy as np

# Path configuration
path_prefix = '../../data'
cable_data_path = f'{path_prefix}/cable/package/100B'


print("Loading cable data...")
merged = create_df_from_path_string(path=cable_data_path)

print(f"Loaded {len(merged)} data points")

dfs = {'cable': merged}

unit, factor, max_val = choose_time_unit_and_max(dfs)


fig, ax = plt.subplots(1, 1, figsize=(12, 8))

delay_values = merged['delay'] * factor

n_bins = 50  
counts, bins, patches = ax.hist(delay_values, bins=50, alpha=0.8, color='#66c2a5', edgecolor='black', linewidth=0.5)

ax.set_xlabel(f'Latency ({unit})', fontsize=12, fontweight='bold')
ax.set_ylabel('Number of Packets', fontsize=12, fontweight='bold')
#ax.set_title(f'Distribution of Latency in Cable Network (100B payload)')


ax.grid(True, alpha=0.3)


median_delay = delay_values.median()
ax.axvline(median_delay, color='red', linestyle='--', linewidth=2, label=f'Median: {median_delay:.2f} {unit}')



ax.legend(loc='upper right', frameon=True, shadow=True, fontsize=14)

plt.tight_layout()


import os
os.makedirs('plots/cable', exist_ok=True)


fig.savefig('plots/cable/cable_histogram.pdf')
print('Saved plots/cable/cable_histogram.pdf')

plt.show()

