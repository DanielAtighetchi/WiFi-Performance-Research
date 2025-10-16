from scripts.utils.data import *
from scripts.stacked_bar import calculate_barchart

path_prefix = '../../data'
pcap_path_prefix = '../../data_wireshark'
paths = ['20ms', '100ms', '1000ms']
frequencies = ['2.4GHz', '5GHz']
colors = {  
            '20' : '#66c2a5',
            '100': '#fc8d62', 
            '1000': '#8da0cb'
            #'10m': '#e78ac3'
}
quantiles = [0.99, 0.999, 0.9999, 1]
hatch = '/'
type = 'beacon'


names = ['20', '100', '1000']

for frequency in frequencies:
    dfs = {}
    for i in range(len(paths)):
        path = paths[i]
        packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=frequency, path=path)

        merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=frequency, path=path, pcap_path_prefix=pcap_path_prefix)

        #df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()
        #print(len(df_filtered))
        #df_filtered.loc[:, "packet_count"] = df_filtered["ID"].map(packet_counts)
        #df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

        #print(df_filtered["packet_count"].value_counts())

        #dfs[path] = df_filtered
        dfs[names[i]] = merged
    
    unit, factor, max = choose_time_unit_and_max(dfs)

    title = f'Effect of {type.capitalize()} on Latency in {frequency} Wi-Fi 6 Networks'
    #if frequency == '2.4GHz':
    #    quantiles = [0.90, 0.99, 0.999, 0.9999, 1]
    #else:
    #    quantiles = [0.90, 0.999, 0.9999, 1]
    calculate_barchart(frequency=frequency, paths=names, dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type, xlabel='Beacon Interval (ms)')