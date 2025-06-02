import socket
import struct

if not hasattr(socket, "SO_TIMESTAMPING"):
    socket.SO_TIMESTAMPING = 37

if not hasattr(socket, "SO_TIMESTAMPING_OPT_ID"):
    socket.SO_TIMESTAMPING_OPT_ID = 54  # 54 is the correct value on Linux

SOF_TIMESTAMPING_RX_HARDWARE = 0x00000040
#SOF_TIMESTAMPING_RAW_HARDWARE = 0x00000200
SOF_TIMESTAMPING_OPT_ID      = 0x00000080

IP = "10.0.0.11"
PORT = 5000
BUFFER_SIZE = 4096

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    # Enable timestamping with OPT_ID
    flags = (SOF_TIMESTAMPING_RX_HARDWARE | SOF_TIMESTAMPING_OPT_ID)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_TIMESTAMPING, flags)
    sock.bind((IP, PORT))
    print(f"Listening on {IP}:{PORT}...")
    print(f"Flags: 0x{flags:08x}")

    results = []

    for _ in range(5):
        data, ancdata, flags, addr = sock.recvmsg(BUFFER_SIZE, 1024)
        
        # Extract packet ID from payload (first 4 bytes)
        packet_id = struct.unpack('I', data[:4])[0]
        payload = data[4:]
        print(f"\nReceived packet {packet_id}: {payload} from {addr}")

        sw_sec = sw_nsec = hw_sec = hw_nsec = raw_hw_sec = raw_hw_nsec = 0

        for cmsg_level, cmsg_type, cmsg_data in ancdata:
            # Extract timestamps
            if (cmsg_level == socket.SOL_SOCKET and
                cmsg_type == socket.SO_TIMESTAMPING):
                print(f"Timestamp data length: {len(cmsg_data)} bytes")
                for i in range(0, len(cmsg_data), 8):
                    chunk = cmsg_data[i:i+8]
                    is_zero = all(b == 0 for b in chunk)
                    print(f"  Bytes {i:2d}-{i+7:2d}: {chunk.hex()} {'(zero)' if is_zero else '(NON-ZERO)'}")
                if len(cmsg_data) >= 48:
                    ts = struct.unpack('qqqqqq', cmsg_data[:48])
                    sw_sec, sw_nsec = ts[0], ts[1]
                    hw_sec, hw_nsec = ts[2], ts[3]
                    raw_hw_sec, raw_hw_nsec = ts[4], ts[5]
                    print(f"  RX SW timestamp:     {sw_sec}.{sw_nsec:09d}")
                    print(f"  RX HW timestamp:     {hw_sec}.{hw_nsec:09d}")
                    print(f"  RX RAW HW timestamp: {raw_hw_sec}.{raw_hw_nsec:09d}")

        # Save the result for this packet
        results.append({
            "packet_id": packet_id,
            "sw": (sw_sec, sw_nsec),
            "hw": (hw_sec, hw_nsec),
            "raw_hw": (raw_hw_sec, raw_hw_nsec),
            "data": payload,
            "addr": addr
        })

    sock.close()

    # Sort results by packet_id
    results.sort(key=lambda entry: entry["packet_id"])

    # Print summary of all results (now ordered)
    print("\nSummary of received packets:")
    for entry in results:
        print(f"Packet ID: {entry['packet_id']}, "
              f"RX SW: {entry['sw'][0]}.{entry['sw'][1]:09d}, "
              f"RX HW: {entry['hw'][0]}.{entry['hw'][1]:09d}, "
              f"RX RAW HW: {entry['raw_hw'][0]}.{entry['raw_hw'][1]:09d}, "
              f"From: {entry['addr']}, Data: {entry['data']}")

    # Write packet_id and rx_raw_hw timestamp to CSV, ordered by packet_id
    if (False):
        with open("rx_raw_hw_timestamps.csv", "w") as f:
            f.write("packet_id,rx_raw_hw_timestamp\n")
            for entry in results:
                ts_float = entry['raw_hw'][0] + entry['raw_hw'][1] / 1e9
                f.write(f"{entry['packet_id']},{ts_float:.9f}\n")

if __name__ == "__main__":
    main()