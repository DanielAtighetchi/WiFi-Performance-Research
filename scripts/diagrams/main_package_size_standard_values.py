from scripts.utils.data import *
from scripts.stacked_bar import calculate_barchart, calculate_barchart_from_dfs

import matplotlib.pyplot as plt

path_prefix = '../../tmp_data/results/packet_size'
#pcap_path_prefix = '../../data_wireshark'
paths = ['20B', '100B', '500B', '1000B', '1472B', '1500B']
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
type = 'package size'


dfs = {}
for path in paths:
    #packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=frequency, path=path)

    #merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=frequency, path=path, pcap_path_prefix=pcap_path_prefix)
    merged = create_df_from_path_string(path=f'{path_prefix}/{path}')

    #df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()

    #print(len(df_filtered))
    #df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

    #print(df_filtered["packet_count"].value_counts())

    #dfs[path] = df_filtered
    dfs[path] = merged

        
    
unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Effect of {type.capitalize()} on Latency'
#calculate_barchart_from_dfs(paths=paths, dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type)
calculate_barchart_from_dfs(dfs, colors, unit, factor, quantiles, hatch, title, type, "standard_values_packet_size")
