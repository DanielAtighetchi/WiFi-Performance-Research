from scapy.all import PcapReader, UDP
from collections import defaultdict
import re
import csv
import os
import tkinter as tk
from tkinter import filedialog

# Open file dialog to select multiple PCAPNG files
root = tk.Tk()
root.withdraw()
pcap_files = filedialog.askopenfilenames(
    title="Select one or more PCAPNG files",
    filetypes=[("PCAPNG files", "*.pcapng"), ("All files", "*")]
)
if not pcap_files:
    print("No files selected. Exiting.")
    exit(1)

packet_id_regex = re.compile(rb'Packet\s+(\d+)')

for PCAP_FILE in pcap_files:
    base_name = os.path.splitext(os.path.basename(PCAP_FILE))[0]
    CSV_FILE = f"packet_counts_{base_name}.csv"
    print(f"Processing PCAP file: {PCAP_FILE}")

    packet_counts = defaultdict(int)
    count = 0
    min_id = None
    max_id = None

    with PcapReader(PCAP_FILE) as pcap_reader:
        for pkt in pcap_reader:
            if pkt.haslayer(UDP):
                udp = pkt[UDP]
                payload = bytes(udp.payload)
                match = packet_id_regex.search(payload)
                if match:
                    packet_id = int(match.group(1).decode())
                    packet_counts[packet_id] += 1
                    count += 1
                    if min_id is None or packet_id < min_id:
                        min_id = packet_id
                    if max_id is None or packet_id > max_id:
                        max_id = packet_id
                if count % 10000 == 0:
                    print(f"Processed {count} packets...")

    if min_id is None or max_id is None:
        print(f"No packet IDs found in {PCAP_FILE}.")
        continue

    with open(CSV_FILE, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["ID", "Transmis_Count"])
        for packet_id in range(min_id, max_id + 1):
            writer.writerow([packet_id, packet_counts.get(packet_id, 0)])

    print(f"CSV file '{CSV_FILE}' created with all Packet IDs from {min_id} to {max_id}.")