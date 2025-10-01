import numpy as np
import pandas as pd

from scapy.all import PcapReader, rdpcap, UDP, IP, Dot11, Raw
import csv
import socket

def choose_time_unit_and_max(dfs):
    max = 0
    for df in dfs.values():
        max_val = np.max(df['delay'])
        if max_val > max:
            max = max_val
    if max >= 1:
        return 's', 1, max
    elif max >= 1e-3:
        return 'ms', 1e3, max
    elif max >= 1e-6:
        return 'µs', 1e6, max
    else: return 'ns', 1e9, max

def create_df_from_path(path_prefix, type, frequency, path, pcap_path_prefix):
    rx_tstamps = pd.read_csv(f'{path_prefix}/{type}/{frequency}/{path}/receiver_log.csv')
    tx_tstamps = pd.read_csv(f'{path_prefix}/{type}/{frequency}/{path}/sender_log.csv')

    merged = pd.merge(rx_tstamps, tx_tstamps, on='ID', suffixes=('_rx', '_tx'), how='inner')

    merged['delay'] = merged['Timestamp_s_rx'] - merged['Timestamp_s_tx'] + (merged['Timestamp_ns_rx'] - merged['Timestamp_ns_tx']) * 10**(-9)

    return merged

def create_df_from_path_string(path):
    rx_tstamps = pd.read_csv(f'{path}/receiver_log.csv')
    tx_tstamps = pd.read_csv(f'{path}/sender_log.csv')

    merged = pd.merge(rx_tstamps, tx_tstamps, on='ID', suffixes=('_rx', '_tx'), how='inner')

    merged['delay'] = merged['Timestamp_s_rx'] - merged['Timestamp_s_tx'] + (merged['Timestamp_ns_rx'] - merged['Timestamp_ns_tx']) * 10**(-9)

    return merged

def load_pcap_data(pcap_path_prefix, type, frequency, path):
    data_path = f'{pcap_path_prefix}/{type}/{frequency}/{path}/data.pcapng'
    csv_path = f'{pcap_path_prefix}/{type}/{frequency}/{path}/data_count.csv'

    src_ip_filter = "10.0.0.11"

    packet_counts = {}  # packet_number -> count
    try:
        with open(csv_path, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                packet_counts[int(row["packet_number"])] = int(row["count"])
        print("Loaded packet counts from CSV")
    except FileNotFoundError:
        print("CSV not found, need to calculate packet counts")

        count = 0
        with PcapReader(data_path) as pcap:
            for pkt in pcap:        
                if pkt.haslayer(Dot11) and pkt.type == 2:
                    if pkt.haslayer(IP) and pkt.haslayer(UDP):
                        if pkt[IP].src == src_ip_filter:
                            if count % 1000 == 0:
                                print(f"Processed {count} packets...")
                            count+=1
                            data = bytes(pkt[UDP].payload).decode(errors='ignore')
                            try:
                                packet_number = int(data.split()[1])  #second word in this case the packet id
                                if packet_number in packet_counts:
                                    packet_counts[packet_number] += 1
                                else:
                                    packet_counts[packet_number] = 1
                            except (IndexError, ValueError):
                                continue
        print(f"Processed {count} packets...")

        with open(csv_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["packet_number", "count"])  # header
            for pkt_num, count in packet_counts.items():
                writer.writerow([pkt_num, count])

        print('wrote csv file with count data')

    print(f"Wireshark has recorded {len(packet_counts)} Packets for {type} at {frequency} and {path}")

    return packet_counts

def load_pcap_data_from_path_string(path, name="data"):
    data_path = f'{path}/{name}.pcapng'
    csv_path = f'{path}/data_count.csv'

    src_ip_filter = "10.0.0.11"

    packet_counts = {}  # packet_number -> count
    try:
        with open(csv_path, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                packet_counts[int(row["packet_number"])] = int(row["count"])
        print("Loaded packet counts from CSV")
    except FileNotFoundError:
        print("CSV not found, need to calculate packet counts")

        count = 0
        with PcapReader(data_path) as pcap:
            for pkt in pcap:        
                if pkt.haslayer(Dot11) and pkt.type == 2:
                    if pkt.haslayer(IP) and pkt.haslayer(UDP):
                        if pkt[IP].src == src_ip_filter:
                            if count % 1000 == 0:
                                print(f"Processed {count} packets...")
                            count+=1
                            data = bytes(pkt[UDP].payload).decode(errors='ignore')
                            try:
                                packet_number = int(data.split()[1])  #second word in this case the packet id
                                if packet_number in packet_counts:
                                    packet_counts[packet_number] += 1
                                else:
                                    packet_counts[packet_number] = 1
                            except (IndexError, ValueError):
                                continue
        print(f"Processed {count} packets...")

        with open(csv_path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["packet_number", "count"])  # header
            for pkt_num, count in packet_counts.items():
                writer.writerow([pkt_num, count])

        print('wrote csv file with count data')

    print(f"Wireshark has recorded {len(packet_counts)} Packets for path: {path}")

    return packet_counts
