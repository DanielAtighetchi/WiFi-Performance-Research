from scripts.utils.data import *
from scripts.stacked_bar import calculate_barchart

import matplotlib.pyplot as plt
from matplotlib.patches import Patch

path_prefix = '../../data'
pcap_path_prefix = '../../data_wireshark'
paths = ['14B', '100B', '500B', '1000B', '1472B', '1500B']
frequencies = ['WiFi5', 'WiFi6']
colors = {  
            '14' : '#66c2a5',
            '100': '#fc8d62', 
            '500': '#8da0cb',
            '1000': '#e78ac3',
            '1472': '#a6d854',
            '1500': '#ffd92f'
}
colors_freq = {  
            'WiFi5' : '#fc8d62',
            'WiFi6': '#66c2a5'
}
quantiles = [0.99, 0.999, 0.9999, 1]
hatch = '/'
type = 'package'

names = ['14', '100', '500', '1000', '1472', '1500']

dfs_all = {}
for frequency in frequencies:
    dfs = {}
    for i in range(len(paths)):
        path = paths[i]
        packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=frequency, path=path)

        merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=frequency, path=path, pcap_path_prefix=pcap_path_prefix)

        #df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()

        #print(len(df_filtered))
        #df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

        #print(df_filtered["packet_count"].value_counts())

        dfs[names[i]] = merged
    dfs_all[frequency] = dfs

        
    
    unit, factor, max = choose_time_unit_and_max(dfs)

    title = f'Effect of {type.capitalize()} on Latency in 5GHz {frequency} Networks'
    calculate_barchart(frequency=frequency, paths=names, dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type, xlabel='Payload (bytes)')


    plt.figure(figsize=(12, 8))
    for i, path in enumerate(names, 1):
        plt.boxplot(dfs[path]['delay'] * factor, showcaps=True, showfliers=False, positions=[i])
    
    plt.xticks([i + 1 for i in range(len(paths))], paths)

    plt.title(f'Effect of {type.capitalize()} Size on Latency in 5GHz {frequency} Networks [Boxplot]')
    plt.ylabel(f'Delay [{unit}]')
    plt.xlabel("Payload Size")
    plt.savefig(f'./plots/{type}/boxplot_{frequency}.pdf')
    print(f'Saved ./plots/{type}/boxplot_{frequency}.pdf')


positions = [0.9, 
             1.9,
             2.9,
             3.9, 
             4.9,
             5.9,
             1.1, 
             2.1,
             3.1,
             4.1, 
             5.1,
             6.1]

plt.figure(figsize=(12, 8))
i = 0
for key in dfs_all.keys():
    print(key)
    for df in dfs_all[key].values():
        bp = plt.boxplot(df['delay'] * factor, showcaps=True, showfliers=False, positions=[positions[i]], whis=[0,90], label=key, medianprops=dict(color='black', linewidth=2), whiskerprops=dict(color='black'),  patch_artist=True)
        box = bp['boxes'][0]
        box.set_facecolor(colors_freq[key])
        box.set_alpha(0.6)
        box.set_edgecolor('black')
        box.set_linewidth(1)
        if key == 'WiFi6':
            box.set_hatch('///')
        i += 1
plt.xticks([1,2,3,4,5,6], names)
plt.xlabel('Payload (bytes)', fontsize=12, fontweight='bold')
plt.ylabel(f'Latency (ms)', fontsize=12, fontweight='bold')
legend_handles = [
        Patch(facecolor=colors_freq[freq], edgecolor='black', hatch=h, label=freq)
        for h, freq in zip(['', '///'], frequencies)
    ]
plt.legend(handles=legend_handles, title='WiFi Technology', shadow=True)
plt.savefig(f'./plots/{type}/boxplot_combined.pdf')
print(f'Saved ./plots/{type}/boxplot_combined.pdf')