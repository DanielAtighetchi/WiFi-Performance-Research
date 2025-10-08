from scripts.utils.data import *
from scripts.stacked_bar import calculate_barchart

import matplotlib.pyplot as plt

path_prefix = '../../data'
pcap_path_prefix = '../../data_wireshark'
paths = ['14B', '100B', '500B', '1000B', '1472B', '1500B']
frequencies = ['WiFi5', 'WiFi6']
colors = {  
            '14B' : '#66c2a5',
            '100B': '#fc8d62', 
            '500B': '#8da0cb',
            '1000B': '#e78ac3',
            '1472B': '#a6d854',
            '1500B': '#ffd92f'
}
quantiles = [0.90, 0.99, 0.999, 0.9999, 1]
hatch = '/'
type = 'package'


for frequency in frequencies:
    dfs = {}
    for path in paths:
        packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=frequency, path=path)

        merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=frequency, path=path, pcap_path_prefix=pcap_path_prefix)

        df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()

        #print(len(df_filtered))
        df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

        print(df_filtered["packet_count"].value_counts())

        dfs[path] = df_filtered

        
    
    unit, factor, max = choose_time_unit_and_max(dfs)

    title = f'Effect of {type.capitalize()} on Latency in 5GHz {frequency} Networks'
    calculate_barchart(frequency=frequency, paths=paths, dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type)


    plt.figure(figsize=(15, 9))
    for i, path in enumerate(paths, 1):
        plt.boxplot(dfs[path]['delay'] * factor, showcaps=True, showfliers=False, positions=[i])
    
    plt.xticks([i + 1 for i in range(len(paths))], paths)

    plt.title(f'Effect of {type.capitalize()} Size on Latency in 5GHz {frequency} Networks [Boxplot]')
    plt.ylabel(f'Delay [{unit}]')
    plt.xlabel("Payload Size")
    plt.savefig(f'./plots/{type}/boxplot_{frequency}.pdf')
    print(f'Saved ./plots/{type}/boxplot_{frequency}.pdf')