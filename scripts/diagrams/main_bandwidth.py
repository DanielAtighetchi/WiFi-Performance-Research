from scripts.utils.data import *
from scripts.stacked_bar import calculate_barchart

path_prefix = '../../data'
pcap_path_prefix = '../../data_wireshark'
paths = ['20MHz', '40MHz', '80MHz']
frequencies = ['WiFi5', 'WiFi6']
colors = {  
            '20' : '#66c2a5',
            '40': '#fc8d62', 
            '80': '#8da0cb'
            #'10m': '#e78ac3'
}
quantiles = [0.99, 0.999, 0.9999, 1]
hatch = '/'
type = 'bandwidth'

names = ['20', '40', '80']

for frequency in frequencies:
    dfs = {}
    for i in range(len(paths)):
        path = paths[i]
        packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=frequency, path=path)

        merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=frequency, path=path, pcap_path_prefix=pcap_path_prefix)

        #if path == '20MHz' and frequency == 'WiFi5':
        #    df_filtered = merged.copy()
        #else:
        #    df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()

        #print(len(df_filtered))
        #df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

        #print(df_filtered["packet_count"].value_counts())

        dfs[names[i]] = merged
    
    unit, factor, max = choose_time_unit_and_max(dfs)

    title = f'Effect of {type.capitalize()} on Latency in 5GHz {frequency} Networks'
    calculate_barchart(frequency=frequency, paths=names, dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type, xlabel='Channel Width (MHz)')