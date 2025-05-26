import socket
import struct
import time
import csv

IFACE_IP = "10.0.0.11"
PORT = 9999
COUNT = 10
LOG_FILE = "rx_log.csv"

SO_TIMESTAMPING = 37
timestamping_flags = 0x1 | 0x2  # RX HW, TRANSFORMED

def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    s.setsockopt(socket.SOL_SOCKET, SO_TIMESTAMPING, struct.pack("iii", timestamping_flags, 0, 0))
    s.bind((IFACE_IP, PORT))

    with open(LOG_FILE, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["msg_id", "rx_hw_timestamp"])

        print(f"[Receiver] Listening on {IFACE_IP}:{PORT}...")

        for _ in range(COUNT):
            data, ancdata, _, _ = s.recvmsg(1024, 1024)
            msg_id = data.decode()

            rx_hw_ts = None
            for level, type_, cmsg_data in ancdata:
                if level == socket.SOL_SOCKET and type_ == SO_TIMESTAMPING:
                    ts = struct.unpack("qqq", cmsg_data[:24])
                    rx_hw_ts = ts[2] / 1e9
                    break

            if rx_hw_ts:
                print(f"[Receiver] {msg_id} HW RX Timestamp: {rx_hw_ts:.9f}")
                writer.writerow([msg_id, f"{rx_hw_ts:.9f}"])
            else:
                print(f"[Receiver] Warning: No HW RX timestamp for {msg_id}")
                writer.writerow([msg_id, "N/A"])

if __name__ == "__main__":
    main()
