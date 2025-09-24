from scripts.utils.data import *
from scripts.retransmissions import plot_retransmissions

path_prefix = '../../data'
pcap_path_prefix = '../../data_wireshark'
paths = ['20ms', '100ms', '1000ms']
frequencies = ['2.4GHz', '5GHz']
type = 'beacon'


for frequency in frequencies:
    dfs = {}
    for path in paths:
        packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=frequency, path=path)

        merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=frequency, path=path, pcap_path_prefix=pcap_path_prefix)

        df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()
        print(len(df_filtered))
        #df_filtered.loc[:, "packet_count"] = df_filtered["ID"].map(packet_counts)
        df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

        print(df_filtered["packet_count"].value_counts())

        dfs[path] = df_filtered
    
    unit, factor, max = choose_time_unit_and_max(dfs)

    title = f'Effect of {type.capitalize()} on Latency in {frequency} Wi-Fi 6 Networks'
    plot_retransmissions(frequency=frequency, paths=paths, dfs=dfs, unit=unit, factor=factor, title=title, type=type, size=10)