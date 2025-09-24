from scripts.utils.data import *
from scripts.stacked_bar import calculate_barchart
from scripts.stacked_bar_address import calculate_barchart_address

path_prefix = '../../data'
pcap_path_prefix = '../../data_wireshark'
paths = ['unicast_5', 'unicast_6', 'multicast', 'broadcast']
colors = {  
            'unicast_5' : '#66c2a5',
            'unicast_6': '#fc8d62', 
            'multicast': '#8da0cb',
            'broadcast': '#e78ac3'
}
quantiles = [0.90, 0.99, 0.999, 0.9999, 1]
hatch = '/'
type = 'address'



dfs = {}

path = 'unicast'
frequency = 'WiFi5'
packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=path, path=frequency)

merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=path, path=frequency, pcap_path_prefix=pcap_path_prefix)

df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()
print(len(df_filtered))
#df_filtered.loc[:, "packet_count"] = df_filtered["ID"].map(packet_counts)
df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)
print(df_filtered["packet_count"].value_counts())

dfs['unicast_5'] = df_filtered

path = 'unicast'
frequency = 'WiFi6'
packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=path, path=frequency)

merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=path, path=frequency, pcap_path_prefix=pcap_path_prefix)

df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()
print(len(df_filtered))
#df_filtered.loc[:, "packet_count"] = df_filtered["ID"].map(packet_counts)
df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)
print(df_filtered["packet_count"].value_counts())

dfs['unicast_6'] = df_filtered

path = 'multicast'
frequency = '802.11a'
packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=path, path=frequency)

merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=path, path=frequency, pcap_path_prefix=pcap_path_prefix)

df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()
print(len(df_filtered))
#df_filtered.loc[:, "packet_count"] = df_filtered["ID"].map(packet_counts)
df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)
print(df_filtered["packet_count"].value_counts())

dfs['multicast'] = df_filtered

path = 'broadcast'
frequency = '802.11a'
packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=path, path=frequency)

merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=path, path=frequency, pcap_path_prefix=pcap_path_prefix)

df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()
print(len(df_filtered))
#df_filtered.loc[:, "packet_count"] = df_filtered["ID"].map(packet_counts)
df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)
print(df_filtered["packet_count"].value_counts())

dfs['broadcast'] = df_filtered


unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Effect of Addresstype on Latency WiFi Networks'
calculate_barchart_address(dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type)