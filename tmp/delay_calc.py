import csv

tx_log = "tx_log.csv"
rx_log = "rx_log.csv"
output_log = "delay_log.csv"

tx_dict = {}
rx_dict = {}

# Load TX timestamps
with open(tx_log, "r") as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row["tx_hw_timestamp"] != "N/A":
            tx_dict[row["msg_id"]] = float(row["tx_hw_timestamp"])

# Load RX timestamps
with open(rx_log, "r") as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row["rx_hw_timestamp"] != "N/A":
            rx_dict[row["msg_id"]] = float(row["rx_hw_timestamp"])

# Match & calculate delays
with open(output_log, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["msg_id", "tx_hw_timestamp", "rx_hw_timestamp", "one_way_delay_ms"])

    for msg_id in sorted(set(tx_dict) & set(rx_dict)):
        tx = tx_dict[msg_id]
        rx = rx_dict[msg_id]
        delay_ms = (rx - tx) * 1000  # milliseconds
        writer.writerow([msg_id, f"{tx:.9f}", f"{rx:.9f}", f"{delay_ms:.3f}"])

print(f"[Done] Delay log saved to: {output_log}")
