import socket
import struct
import time

if not hasattr(socket, "SO_TIMESTAMPING"):
    socket.SO_TIMESTAMPING = 37
    
if not hasattr(socket, "SO_TIMESTAMPING_OPT_ID"):
    socket.SO_TIMESTAMPING_OPT_ID = 54    
    

SOF_TIMESTAMPING_TX_HARDWARE = 0x00000002
#SOF_TIMESTAMPING_RAW_HARDWARE = 0x00000200
SOF_TIMESTAMPING_OPT_ID = 0x00000080

IP = "10.0.0.11"
PORT = 5000
BUFFER_SIZE = 4096

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    # Enable hardware TX timestamping and OPT_ID
    flags = (SOF_TIMESTAMPING_TX_HARDWARE | SOF_TIMESTAMPING_OPT_ID)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_TIMESTAMPING, flags)

    results = []

    for i in range(5):
        packet_id = i + 1  # Unique ID for each packet
        data = f"data {packet_id}".encode()

        # Attach the packet ID as ancillary data
        cmsg = [
            (socket.SOL_SOCKET, socket.SO_TIMESTAMPING_OPT_ID, struct.pack('I', packet_id))
        ]

        # Send the packet with the ID
        sock.sendmsg([data], cmsg, 0, (IP, PORT))
        print(f"Sent packet {packet_id}")

        # Wait for the TX timestamp (may need to loop if multiple cmsgs are received)
        tx_sw = tx_hw = tx_raw_hw = (0, 0)
        got_timestamp = False
        start = time.time()
        while not got_timestamp and (time.time() - start) < 2:
            try:
                _, ancdata, _, _ = sock.recvmsg(BUFFER_SIZE, 1024)
            except BlockingIOError:
                continue
            rx_packet_id = None
            for cmsg_level, cmsg_type, cmsg_data in ancdata:
                if (cmsg_level == socket.SOL_SOCKET and
                    cmsg_type == socket.SO_TIMESTAMPING_OPT_ID):
                    rx_packet_id = struct.unpack('I', cmsg_data[:4])[0]
                if (cmsg_level == socket.SOL_SOCKET and
                    cmsg_type == socket.SO_TIMESTAMPING):
                    if len(cmsg_data) >= 48:
                        ts = struct.unpack('qqqqqq', cmsg_data[:48])
                        tx_sw = (ts[0], ts[1])
                        tx_hw = (ts[2], ts[3])
                        tx_raw_hw = (ts[4], ts[5])
                        got_timestamp = True
            if rx_packet_id == packet_id:
                break

        results.append({
            "packet_id": packet_id,
            "tx_sw": tx_sw,
            "tx_hw": tx_hw,
            "tx_raw_hw": tx_raw_hw,
            "data": data
        })

    sock.close()

    # Sort results by packet_id
    results.sort(key=lambda entry: entry["packet_id"])

    print("\nSummary of sent packets and TX timestamps:")
    for entry in results:
        print(f"Packet ID: {entry['packet_id']}, "
              f"TX SW: {entry['tx_sw'][0]}.{entry['tx_sw'][1]:09d}, "
              f"TX HW: {entry['tx_hw'][0]}.{entry['tx_hw'][1]:09d}, "
              f"TX RAW HW: {entry['tx_raw_hw'][0]}.{entry['tx_raw_hw'][1]:09d}, "
              f"Data: {entry['data']}")

    # Write packet_id and tx_raw_hw timestamp to CSV, ordered by packet_id

    if(False):
        with open("tx_raw_hw_timestamps.csv", "w") as f:
            f.write("packet_id,tx_raw_hw_timestamp\n")
            for entry in results:
                ts_float = entry['tx_raw_hw'][0] + entry['tx_raw_hw'][1] / 1e9
                f.write(f"{entry['packet_id']},{ts_float:.9f}\n")

if __name__ == "__main__":
    main()
