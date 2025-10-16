from scripts.utils.data import *
from scripts.stacked_bar import calculate_barchart, calculate_barchart_from_dfs

import matplotlib.pyplot as plt

path_prefix = '../../data/'
#pcap_path_prefix = '../../data_wireshark'
paths = ['security/WPA2/WiFi5/5GHz', 'security/WPA2/WiFi6/5GHz', 'security/WPA2/WiFi6/2.4GHz', 'security/WPA3/WiFi5/5GHz', 'security/WPA3/WiFi6/5GHz', 'security/WPA3/WiFi6/2.4GHz']
colors = [  
            '#66c2a5',
            '#fc8d62', 
            '#8da0cb'


]
quantiles = [0.99, 0.999, 0.9999, 1]
hatch = '/'
type = 'security'

names = ['Open', 'WPA2', 'WPA3']

# WiFi 5
paths = ['bandwidth/WiFi5/80MHz', 'security/WPA2/WiFi5/5GHz', 'security/WPA3/WiFi5/5GHz']
dfs = {}
for i in range(len(paths)):
    #packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=frequency, path=path)

    #merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=frequency, path=path, pcap_path_prefix=pcap_path_prefix)
    merged = create_df_from_path_string(path=f'{path_prefix}/{paths[i]}')

    #df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()

    #print(len(df_filtered))
    #df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

    #print(df_filtered["packet_count"].value_counts())

    #dfs[path] = df_filtered
    dfs[names[i]] = merged

        
    
unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Effect of Encryption on Latency in WiFi 5 5GHz Networks'
#calculate_barchart_from_dfs(paths=paths, dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type)
calculate_barchart_from_dfs(dfs, colors, unit, factor, quantiles, hatch, title, type, "WiFi_5_5GHz", xlabel='Security Mode')

# Boxplot
plt.figure(figsize=(15, 9))
for i, path in enumerate(names, 1):
    plt.boxplot(dfs[path]['delay'] * factor, showcaps=True, showfliers=False, positions=[i])
    
    plt.xticks([i + 1 for i in range(len(names))], names)

    plt.title(f'Effect of Encryption on Latency in 5GHz WiFi 5 Networks [Boxplot]')
    plt.ylabel(f'Delay [{unit}]')
    plt.xlabel("Security")
    plt.savefig(f'./plots/{type}/boxplot_WiFi_5_5GHz.pdf')
    print(f'Saved ./plots/{type}/boxplot_WiFi_5_5GHz.pdf')

# WiFi 6 2.4 GHz
paths = ['distance/2.4GHz/2m', 'security/WPA2/WiFi6/2.4GHz', 'security/WPA3/WiFi6/2.4GHz']
dfs = {}
for i in range(len(paths)):
    #packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=frequency, path=path)

    #merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=frequency, path=path, pcap_path_prefix=pcap_path_prefix)
    merged = create_df_from_path_string(path=f'{path_prefix}/{paths[i]}')

    #df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()

    #print(len(df_filtered))
    #df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

    #print(df_filtered["packet_count"].value_counts())

    #dfs[path] = df_filtered
    dfs[names[i]] = merged

        
    
unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Effect of Encryption on Latency in WiFi 6 2.4GHz Networks'
#calculate_barchart_from_dfs(paths=paths, dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type)
calculate_barchart_from_dfs(dfs, colors, unit, factor, quantiles, hatch, title, type, "WiFi_6_2.4GHz", xlabel='Security Mode')

# Boxplot
plt.figure(figsize=(15, 9))
for i, path in enumerate(names, 1):
    plt.boxplot(dfs[path]['delay'] * factor, showcaps=True, showfliers=False, positions=[i])
    
    plt.xticks([i + 1 for i in range(len(names))], names)

    plt.title(f'Effect of Encryption on Latency in 2.4GHz WiFi 6 Networks [Boxplot]')
    plt.ylabel(f'Delay [{unit}]')
    plt.xlabel("Security")
    plt.savefig(f'./plots/{type}/boxplot_WiFi_6_2.4GHz.pdf')
    print(f'Saved ./plots/{type}/boxplot_WiFi_6_2.4GHz.pdf')

# WiFi 6 5 GHz
paths = ['distance/5GHz/2m', 'security/WPA2/WiFi6/5GHz', 'security/WPA3/WiFi6/5GHz']
dfs = {}
for i in range(len(paths)):
    #packet_counts = load_pcap_data(pcap_path_prefix=pcap_path_prefix, type=type, frequency=frequency, path=path)

    #merged = create_df_from_path(path_prefix=path_prefix, type=type, frequency=frequency, path=path, pcap_path_prefix=pcap_path_prefix)
    merged = create_df_from_path_string(path=f'{path_prefix}/{paths[i]}')

    #df_filtered = merged[merged["ID"].isin(packet_counts.keys())].copy()

    #print(len(df_filtered))
    #df_filtered["packet_count"] = df_filtered["ID"].map(packet_counts)

    #print(df_filtered["packet_count"].value_counts())

    #dfs[path] = df_filtered
    dfs[names[i]] = merged

        
    
unit, factor, max = choose_time_unit_and_max(dfs)

title = f'Effect of Encryption on Latency in WiFi 6 5GHz Networks'
#calculate_barchart_from_dfs(paths=paths, dfs=dfs, colors=colors, unit=unit, factor=factor, quantiles=quantiles, hatch=hatch, title=title, type=type)
calculate_barchart_from_dfs(dfs, colors, unit, factor, quantiles, hatch, title, type, "WiFi_6_5GHz", xlabel='Security Mode')

# Boxplot
plt.figure(figsize=(12, 8))
for i, path in enumerate(names, 1):
    plt.boxplot(dfs[path]['delay'] * factor, showcaps=True, showfliers=False, positions=[i])
    
    plt.xticks([i + 1 for i in range(len(names))], names)

    plt.title(f'Effect of Encryption on Latency in 5GHz WiFi 6 Networks [Boxplot]')
    plt.ylabel(f'Delay [{unit}]')
    plt.xlabel("Security")
    plt.savefig(f'./plots/{type}/boxplot_WiFi_6_5GHz.pdf')
    print(f'Saved ./plots/{type}/boxplot_WiFi_6_5GHz.pdf')