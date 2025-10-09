from scripts.utils.data import *
from scripts.stacked_bar import calculate_barchart, calculate_barchart_from_dfs
from scripts.retransmissions import plot_retransmissions, plot_retransmissions_from_dfs

import matplotlib.pyplot as plt

path_prefix = '../../tmp_data/retransmission_test/'
pcap_path_prefix = '../../tmp_data/retransmission_test/retrans'
colors = [  
            '#66c2a5',
            '#fc8d62'


]
quantiles = [0.90, 0.99, 0.999, 0.9999, 1]
hatch = '/'
type = 'test'

# WiFi 5
dfs = {}
packet_counts = load_pcap_data_from_path_string(pcap_path_prefix, name="packets")

#merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=frequency, path=path, pcap_path_prefix=pcap_path_prefix)
merged = create_df_from_path_string(path=f'{path_prefix}')
df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()

print(len(df_filtered))
df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

print(df_filtered["packet_count"].value_counts())

print(df_filtered[df_filtered['delay'] == df_filtered['delay'].max()]['ID'])


dfs['test'] = df_filtered
#dfs[names[i]] = merged

        
    
unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Effect of Encryption on Latency in WiFi 5 5GHz Networks'
#calculate_barchart_from_dfs(paths=paths, dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type)
calculate_barchart_from_dfs(dfs, colors, unit, factor, quantiles, hatch, title, type, "WiFi_5_5GHz")

plot_retransmissions_from_dfs(dfs, unit, factor, title, type, 10, "WiFi_5_5GHz")

# Boxplot
#plt.figure(figsize=(15, 9))
#for i, path in enumerate(names, 1):
#    plt.boxplot(dfs[path]['delay'] * factor, showcaps=True, showfliers=False, positions=[i])
#    
#    plt.xticks([i + 1 for i in range(len(names))], names)
#
#    plt.title(f'Effect of Encryption on Latency in 5GHz WiFi 5 Networks [Boxplot]')
#    plt.ylabel(f'Delay [{unit}]')
#    plt.xlabel("Security")
#    plt.savefig(f'./plots/{type}/boxplot_WiFi_5_5GHz.pdf')
#    print(f'Saved ./plots/{type}/boxplot_WiFi_5_5GHz.pdf')

