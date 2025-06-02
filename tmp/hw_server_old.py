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

    results = []  # Store (packet_id, sw, hw, raw_hw) tuples

    for _ in range(5):
        data, ancdata, flags, addr = sock.recvmsg(BUFFER_SIZE, 1024)
        print(f"\nReceived: {data} from {addr}")

        packet_id = None
        sw_sec = sw_nsec = hw_sec = hw_nsec = raw_hw_sec = raw_hw_nsec = 0

        for cmsg_level, cmsg_type, cmsg_data in ancdata:
            # Extract the packet ID if present
            if (cmsg_level == socket.SOL_SOCKET and
                cmsg_type == socket.SO_TIMESTAMPING_OPT_ID):
                print(f"Ancillary data length: {len(cmsg_data)} bytes")
                print(f"All bytes: {cmsg_data.hex()}")
                for i in range(0, len(cmsg_data) - 3, 4):
                    candidate = struct.unpack('I', cmsg_data[i:i+4])[0]
                    print(f"bytes {i}-{i+3}: {cmsg_data[i:i+4].hex()} -> {candidate}")
                # The ID is a 4-byte unsigned int
                packet_id = struct.unpack('I', cmsg_data[:4])[0]
                print(f"  Extracted packet ID: {packet_id}")

            # Extract timestamps
            if (cmsg_level == socket.SOL_SOCKET and
                cmsg_type == socket.SO_TIMESTAMPING):
                print(f"Timestamp data length: {len(cmsg_data)} bytes")
                print(f"All bytes: {cmsg_data.hex()}")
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
            "data": data,
            "addr": addr
        })

    sock.close()

    # Sort results by packet_id
    results.sort(key=lambda entry: entry["packet_id"])

    # Print summary of all results (now ordered)
    print("\nSummary of received packets:")
    for entry in results:
        print(f"Packet ID: {entry['packet_id']}, "
              f"SW: {entry['sw'][0]}.{entry['sw'][1]:09d}, "
              f"HW: {entry['hw'][0]}.{entry['hw'][1]:09d}, "
              f"RAW HW: {entry['raw_hw'][0]}.{entry['raw_hw'][1]:09d}, "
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
