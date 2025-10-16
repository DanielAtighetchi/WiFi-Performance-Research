from scripts.utils.data import *
from scripts.stacked_bar import calculate_barchart_from_dfs
from scripts.retransmissions import plot_retransmissions_from_dfs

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
quantiles = [0.99, 0.999, 0.9999, 1]
hatch = '/'
type = 'devices'


paths = [
    #f"/package/WiFi5/100B",
    f"/bandwidth/WiFi5/80MHz",
    f"/{type}/WiFi5/passive/1",
    f"/{type}/WiFi5/passive/2",
    f"/{type}/WiFi5/passive/3",
    f"/{type}/WiFi5/passive/4"
]

pcap_paths = [
    #f"/package/WiFi5/100B",
    f"/bandwidth/WiFi5/80MHz",
    f"/{type}/WiFi5/Passive1",
    f"/{type}/WiFi5/Passive2",
    f"/{type}/WiFi5/Passive3",
    f"/{type}/WiFi5/Passive4"
]

ids = [
    "0",
    "1",
    "2",
    "3",
    "4"
]


dfs = {}
for i in range(len(paths)):
    if i == 0:
        packet_counts = load_pcap_data_from_path_string(path=f"{pcap_path_prefix}{pcap_paths[i]}")
    else:
        packet_counts = load_pcap_data_from_path_string(path=f"{pcap_path_prefix}{pcap_paths[i]}", name='packets')

    merged = create_df_from_path_string(path=f"{path_prefix}{paths[i]}")

    #df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()

    #print(len(df_filtered))
    #df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

    #print(df_filtered["packet_count"].value_counts())

    dfs[ids[i]] = merged

        
    
unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Latency of {type} Network for different passive devices'
calculate_barchart_from_dfs(dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type, save_title_addon="WiFi_5", xlabel='Number of Devices (passive)')

#title =f'Retransmissions of WiFi 5 Network for different passive devices'
#plot_retransmissions_from_dfs(dfs=dfs, unit=unit, factor=factor, title=title, type=type, size=7, title_addon="WiFi_5")

paths = [
    #f"/package/WiFi6/100B",
    f"/bandwidth/WiFi6/80MHz",
    f"/{type}/WiFi6/5GHz/passive/1",
    f"/{type}/WiFi6/5GHz/passive/2",
    f"/{type}/WiFi6/5GHz/passive/3",
    f"/{type}/WiFi6/5GHz/passive/4"
]

pcap_paths = [
    #f"/package/WiFi6/100B",
    f"/bandwidth/WiFi6/80MHz",
    f"/{type}/WiFi6/Passive1",
    f"/{type}/WiFi6/Passive2",
    f"/{type}/WiFi6/Passive3",
    f"/{type}/WiFi6/Passive4"
]

ids = [
    "0",
    "1",
    "2",
    "3",
    "4"
]


dfs = {}
for i in range(len(paths)):
    if i == 0:
        packet_counts = load_pcap_data_from_path_string(path=f"{pcap_path_prefix}{pcap_paths[i]}")
    else:
        packet_counts = load_pcap_data_from_path_string(path=f"{pcap_path_prefix}{pcap_paths[i]}", name='packets')

    merged = create_df_from_path_string(path=f"{path_prefix}{paths[i]}")

    #df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()

    #print(len(df_filtered))
    #df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

    #print(df_filtered["packet_count"].value_counts())

    dfs[ids[i]] = merged

        
    
unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Latency of 5GHz WiFi 6 Network for different passive devices'
calculate_barchart_from_dfs(dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type, save_title_addon="WiFi_6", xlabel='Number of Devices (passive)')

#title =f'Retransmissions of 5GHz WiFi 6 Network for different passive devices'
#plot_retransmissions_from_dfs(dfs=dfs, unit=unit, factor=factor, title=title, type=type, size=7, title_addon="WiFi_6")


# active devices
quantiles = [0.99, 0.999, 0.9999, 1]

paths = [
    #f"/package/WiFi5/100B",
    f"/bandwidth/WiFi5/80MHz",
    #f"/{type}/WiFi5/passive/1",
    f"/{type}/WiFi5/active/2",
    #f"/{type}/WiFi5/passive/3",
    f"/{type}/WiFi5/active/4"
]

#pcap_paths = [
#    #f"/package/WiFi5/100B",
#    f"/{type}/WiFi5/Passive1",
#    f"/{type}/WiFi5/Passive2",
#    f"/{type}/WiFi5/Passive3",
#    f"/{type}/WiFi5/Passive4"
#]

ids = [
    "0",
    #"1",
    "2",
    #"3",
    "4"
]


dfs = {}
for i in range(len(paths)):
    #if i == 0:
    #    packet_counts = load_pcap_data_from_path_string(path=f"{pcap_path_prefix}{pcap_paths[i]}")
    #else:
    #    packet_counts = load_pcap_data_from_path_string(path=f"{pcap_path_prefix}{pcap_paths[i]}", name='packets')

    merged = create_df_from_path_string(path=f"{path_prefix}{paths[i]}")

    #df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()

    #print(len(df_filtered))
    #df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

    #print(df_filtered["packet_count"].value_counts())

    #dfs[ids[i]] = df_filtered
    dfs[ids[i]] = merged

        
    
unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Latency of 5GHz WiFi 5 Network for different active devices'
calculate_barchart_from_dfs(dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type, save_title_addon="WiFi_5_active", ylim_top=44, xlabel='Number of Devices (active)')

#title =f'Retransmissions of WiFi 5 Network for different passive devices'
#plot_retransmissions_from_dfs(dfs=dfs, unit=unit, factor=factor, title=title, type=type, size=7, title_addon="WiFi_5")

paths = [
    #f"/package/WiFi6/100B",
    f"/bandwidth/WiFi6/80MHz",
    #f"/{type}/WiFi6/5GHz/passive/1",
    f"/{type}/WiFi6/5GHz/active/2",
    #f"/{type}/WiFi6/5GHz/passive/3",
    f"/{type}/WiFi6/5GHz/active/4"
]

#pcap_paths = [
#    #f"/package/WiFi6/100B",
#    f"/{type}/WiFi6/Passive1",
#    f"/{type}/WiFi6/Passive2",
#    f"/{type}/WiFi6/Passive3",
#    f"/{type}/WiFi6/Passive4"
#]

ids = [
    "0",
    #"1",
    "2",
    #"3",
    "4"
]


dfs = {}
for i in range(len(paths)):
    #if i == 0:
    #    packet_counts = load_pcap_data_from_path_string(path=f"{pcap_path_prefix}{pcap_paths[i]}")
    #else:
    #    packet_counts = load_pcap_data_from_path_string(path=f"{pcap_path_prefix}{pcap_paths[i]}", name='packets')

    merged = create_df_from_path_string(path=f"{path_prefix}{paths[i]}")

    #df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()

    #print(len(df_filtered))
    #df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

    #print(df_filtered["packet_count"].value_counts())

    #dfs[ids[i]] = df_filtered
    dfs[ids[i]] = merged

        
    
unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Latency of 5GHz WiFi 6 Network for different active devices'
calculate_barchart_from_dfs(dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type, save_title_addon="WiFi_6_active", ylim_top=44, xlabel='Number of Devices (active)')

#title =f'Retransmissions of 5GHz WiFi 6 Network for different passive devices'
#plot_retransmissions_from_dfs(dfs=dfs, unit=unit, factor=factor, title=title, type=type, size=7, title_addon="WiFi_6")