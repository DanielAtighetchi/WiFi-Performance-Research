from scripts.utils.data import *
from scripts.retransmissions import plot_retransmissions

path_prefix = '../../data'
pcap_path_prefix = '../../data_wireshark'
paths = ['unicast_5', 'unicast_6', 'multicast', 'broadcast']
type = 'address'


path = 'unicast'
frequency = 'WiFi5'

packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=path, path=frequency)

merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=path, path=frequency, pcap_path_prefix=pcap_path_prefix)

df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()
print(len(df_filtered))
        #df_filtered.loc[:, "packet_count"] = df_filtered["ID"].map(packet_counts)
df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

print(df_filtered["packet_count"].value_counts())

dfs = {f'{path}': df_filtered}

unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Effect of {type.capitalize()} on Latency in {frequency} Networks'
plot_retransmissions(frequency=frequency, paths=[path], dfs=dfs, unit=unit, factor=factor, title=title, type=type, size=7)



path = 'unicast'
frequency = 'WiFi6'

packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=path, path=frequency)

merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=path, path=frequency, pcap_path_prefix=pcap_path_prefix)

df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()
print(len(df_filtered))
        #df_filtered.loc[:, "packet_count"] = df_filtered["ID"].map(packet_counts)
df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

print(df_filtered["packet_count"].value_counts())

dfs = {f'{path}': df_filtered}

unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Effect of {type.capitalize()} on Latency in {frequency} Networks'
plot_retransmissions(frequency=frequency, paths=[path], dfs=dfs, unit=unit, factor=factor, title=title, type=type, size=7)



path = 'broadcast'
frequency = '802.11a'

packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=path, path=frequency)

merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=path, path=frequency, pcap_path_prefix=pcap_path_prefix)

df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()
print(len(df_filtered))
        #df_filtered.loc[:, "packet_count"] = df_filtered["ID"].map(packet_counts)
df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

print(df_filtered["packet_count"].value_counts())

dfs = {f'{path}': df_filtered}

unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Effect of {type.capitalize()} on Latency in 5GHz Networks'
plot_retransmissions(frequency=frequency, paths=[path], dfs=dfs, unit=unit, factor=factor, title=title, type=type, size=7)



path = 'multicast'
frequency = '802.11a'

packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=path, path=frequency)

merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=path, path=frequency, pcap_path_prefix=pcap_path_prefix)

df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()
print(len(df_filtered))
        #df_filtered.loc[:, "packet_count"] = df_filtered["ID"].map(packet_counts)
df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

print(df_filtered["packet_count"].value_counts())

dfs = {f'{path}': df_filtered}

unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Effect of {type.capitalize()} on Latency in 5GHz Networks'
plot_retransmissions(frequency=frequency, paths=[path], dfs=dfs, unit=unit, factor=factor, title=title, type=type, size=7)