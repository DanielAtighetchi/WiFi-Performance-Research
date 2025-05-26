import socket
import struct
import time
import select
import csv

DEST_IP = "10.0.0.11"
SRC_IP = "10.0.0.12"
PORT = 9999
COUNT = 10
LOG_FILE = "tx_log.csv"

SO_TIMESTAMPING = 37
timestamping_flags = 0x1 | 0x4 | 0x10  # TX HW, RAW HW

def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    s.setsockopt(socket.SOL_SOCKET, SO_TIMESTAMPING, struct.pack("iii", timestamping_flags, 0, 0))
    s.bind((SRC_IP, 0))
    s.setblocking(False)

    with open(LOG_FILE, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["msg_id", "tx_hw_timestamp"])

        for i in range(COUNT):
            msg_id = f"msg{i}"
            s.sendto(msg_id.encode(), (DEST_IP, PORT))
            print(f"[Sender] Sent {msg_id}")

            tx_hw_ts = None
            start = time.time()

            while time.time() - start < 1:
                r, _, _ = select.select([s], [], [], 0.1)
                if s in r:
                    try:
                        _, ancdata, *_ = s.recvmsg(128, 1024)
                        for cmsg_level, cmsg_type, cmsg_data in ancdata:
                            if cmsg_level == socket.SOL_SOCKET and cmsg_type == SO_TIMESTAMPING:
                                ts = struct.unpack("qqq", cmsg_data[:24])
                                tx_hw_ts = ts[2] / 1e9
                                writer.writerow([msg_id, f"{tx_hw_ts:.9f}"])
                                print(f"[Sender] {msg_id} HW TX Timestamp: {tx_hw_ts:.9f}")
                                break
                        if tx_hw_ts is not None:
                            break
                    except BlockingIOError:
                        pass

            if tx_hw_ts is None:
                print(f"[Sender] Warning: No HW TX timestamp for {msg_id}")
                writer.writerow([msg_id, "N/A"])

            time.sleep(0.5)

if __name__ == "__main__":
    main()
