from scapy.all import PcapReader, UDP
from collections import defaultdict
import re
import csv

PCAP_FILE = "23.06_wifi_close_g_udp.pcapng"
CSV_FILE = "packet_counts_23.06_wifi_close_g_udp.csv"
MIN_ID = 0
MAX_ID = 99999

packet_id_regex = re.compile(rb'Packet\s+(\d+)')
packet_counts = defaultdict(int)

with PcapReader(PCAP_FILE) as pcap_reader:
    for pkt in pcap_reader:
        if pkt.haslayer(UDP):
            udp = pkt[UDP]
            payload = bytes(udp.payload)
            match = packet_id_regex.search(payload)
            if match:
                packet_id = match.group(1).decode()
                current_count = packet_counts[packet_id]
                if current_count == 1:
                    print(f"Packet ID {packet_id} found for the second time")
                elif current_count > 1:
                    print(f"Packet ID {packet_id} found for the {current_count + 1}th time")    
                packet_counts[packet_id] += 1
                

with open(CSV_FILE, "w", newline="") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(["ID", "Transmis_Count"])  
    for packet_id in range(MIN_ID, MAX_ID + 1):
        count = packet_counts.get(str(packet_id), 0)
        writer.writerow([packet_id, count])

print(f"CSV file '{CSV_FILE}' created with all Packet IDs from {MIN_ID} to {MAX_ID}.")