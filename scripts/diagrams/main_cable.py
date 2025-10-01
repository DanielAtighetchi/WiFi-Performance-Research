from scripts.utils.data import *
from scripts.stacked_bar import calculate_barchart_from_dfs

import matplotlib.pyplot as plt

path_prefix = '../../data'
pcap_path_prefix = '../../data_wireshark'
colors = [ 
            '#66c2a5',
            '#fc8d62', 
            '#8da0cb',
            '#e78ac3',
            '#a6d854',
            '#ffd92f'
]
quantiles = [0.90, 0.99, 0.999, 0.9999, 1]
hatch = '/'
type = 'cable'


paths = [
    f"/{type}/package/100B",
    f"/{type}/address/broadcast",
    f"/{type}/address/multicast",
]

ids = [
    "unicast",
    "broadcast",
    "multicast"
]


dfs = {}
for i in range(len(paths)):
    #packet_counts = load_pcap_data_from_path_string(path=path)

    merged = create_df_from_path_string(path=f"{path_prefix}{paths[i]}")

    #df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()

    #print(len(df_filtered))
    #df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

    #print(df_filtered["packet_count"].value_counts())

    dfs[ids[i]] = merged

        
    
unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Latency of Cable for different address types'
calculate_barchart_from_dfs(dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type, save_title_addon='address_type')

paths = [
    f"/{type}/package/14B",
    f"/{type}/package/100B",
    f"/{type}/package/500B",
    f"/{type}/package/1000B",
    f"/{type}/package/1472B",
    f"/{type}/package/1500B"
]

ids = [
    "14B",
    "100B",
    "500B",
    "1000B",
    "1472B",
    "1500B"
]


dfs = {}
for i in range(len(paths)):
    #packet_counts = load_pcap_data_from_path_string(path=path)

    merged = create_df_from_path_string(path=f"{path_prefix}{paths[i]}")

    #df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()

    #print(len(df_filtered))
    #df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

    #print(df_filtered["packet_count"].value_counts())

    dfs[ids[i]] = merged

        
    
unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Latency of Cable for different packet sizes'
calculate_barchart_from_dfs(dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type, save_title_addon='packet_size')


    #plt.figure(figsize=(15, 9))
    #for i, path in enumerate(paths, 1):
    #    plt.boxplot(dfs[path]['delay'] * factor, showcaps=True, showfliers=False, positions=[i])


    #plt.xlabel(f'Distance')
    #plt.ylabel(f'Delay {unit}')
    #plt.title("0-90% Quantile")
    #plt.savefig(f'./plots/{type}/boxplot_{frequency}.pdf')
    #print(f'Saved ./plots/{type}/boxplot_{frequency}.pdf')