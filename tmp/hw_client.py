import socket
import struct
import time

if not hasattr(socket, "SO_TIMESTAMPING"):
    socket.SO_TIMESTAMPING = 37

if not hasattr(socket, "SO_TIMESTAMPING_OPT_ID"):
    socket.SO_TIMESTAMPING_OPT_ID = 54    

SOF_TIMESTAMPING_TX_HARDWARE = 0x00000001
SOF_TIMESTAMPING_RAW_HARDWARE = 0x00000200
SOF_TIMESTAMPING_OPT_ID = 0x00000080

MSG_ERRQUEUE = 0x2000

IP = "10.0.0.11"
PORT = 5000
BUFFER_SIZE = 4096

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    # Enable hardware TX timestamping (without OPT_ID)
    flags = SOF_TIMESTAMPING_TX_HARDWARE | SOF_TIMESTAMPING_RAW_HARDWARE
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_TIMESTAMPING, flags)

    results = []

    for i in range(5):
        packet_id = i + 1  # Unique ID for each packet
        
        # Include packet ID in payload
        payload = f"data {packet_id}".encode()
        data = struct.pack('I', packet_id) + payload

        # Send the packet without ancillary data for packet ID
        sock.sendto(data, (IP, PORT))
        #sock.sendmsg([data], [], 0, (IP, PORT))
        print(f"Sent packet {packet_id}")

        # Wait for the TX timestamp
        tx_sw = tx_hw = tx_raw_hw = (0, 0)
        got_timestamp = False
        start = time.time()
        while not got_timestamp and (time.time() - start) < 2:
            try:
                # Add debug print before receiving
                _, ancdata, _, _ = sock.recvmsg(BUFFER_SIZE, 1024, MSG_ERRQUEUE)
                
                # Debug prints for received ancdata
                print(f"Received {len(ancdata)} control message(s) from error queue")
                
                for idx, (cmsg_level, cmsg_type, cmsg_data) in enumerate(ancdata):
                    print(f"  Control message #{idx+1}:")
                    print(f"    Level: {cmsg_level} (SOL_SOCKET={socket.SOL_SOCKET})")
                    print(f"    Type: {cmsg_type} (SO_TIMESTAMPING={socket.SO_TIMESTAMPING})")
                    print(f"    Data length: {len(cmsg_data)} bytes")
                    print(f"    Data hex: {cmsg_data.hex()}")
                    
                    # Continue with existing logic
                    if (cmsg_level == socket.SOL_SOCKET and
                        cmsg_type == socket.SO_TIMESTAMPING):
                        if len(cmsg_data) >= 48:
                            ts = struct.unpack('qqqqqq', cmsg_data[:48])
                            print(f"    Timestamps: {ts}")
                            tx_sw = (ts[0], ts[1])
                            tx_hw = (ts[2], ts[3])
                            tx_raw_hw = (ts[4], ts[5])
                            got_timestamp = True
                            break
                        else:
                            print(f"    Data too short for timestamp: {len(cmsg_data)} bytes")
            except BlockingIOError:
                continue
            except Exception as e:
                print(f"ERROR: {type(e).__name__}: {e}")
                continue
        
        if not got_timestamp:
            print(f"WARNING: No TX timestamp received for packet {packet_id}, moving on...")

        results.append({
            "packet_id": packet_id,
            "tx_sw": tx_sw,
            "tx_hw": tx_hw,
            "tx_raw_hw": tx_raw_hw,
            "data": payload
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
