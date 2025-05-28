import socket
import struct
import time

IP = "10.0.0.11"
PORT = 5000
BUFFER_SIZE = 4096

SO_TIMESTAMPING = 37
SOF_TIMESTAMPING_TX_HARDWARE = 0x00000001
SOF_TIMESTAMPING_RX_HARDWARE = 0x00000002
SOF_TIMESTAMPING_RAW_HARDWARE = 0x00000008
SOF_TIMESTAMPING_OPT_ID = 0x00000080

TIMESTAMP_FLAGS = (
    SOF_TIMESTAMPING_RX_HARDWARE |
    SOF_TIMESTAMPING_RAW_HARDWARE |
    SOF_TIMESTAMPING_OPT_ID
)

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.setsockopt(socket.SOL_SOCKET, SO_TIMESTAMPING, TIMESTAMP_FLAGS)
    sock.bind((IP, PORT))
    print(f"Listening on {IP}:{PORT}...")
    
    # Store received timestamps by packet ID
    rx_timestamps = {}
    packets_received = 0
    
    while packets_received < 5:  # Expect 5 packets from client
        try:
            data, ancdata, msg_flags, addr = sock.recvmsg(BUFFER_SIZE, 1024)
            
            # Extract packet ID from payload
            try:
                packet_id = int(data.decode().strip())
            except (ValueError, UnicodeDecodeError):
                print(f"Invalid packet data: {data}")
                continue
            
            # Extract hardware RX timestamp
            hw_rx_ts = None
            for cmsg_level, cmsg_type, cmsg_data in ancdata:
                if cmsg_level == socket.SOL_SOCKET and cmsg_type == SO_TIMESTAMPING:
                    # Unpack timestamps: [software, hw_tx, hw_rx]
                    ts = struct.unpack('qqq', cmsg_data[:24])
                    # For RX, we want the hardware RX timestamp (index 2)
                    hw_rx_ts = ts[2] if len(ts) > 2 else ts[1]
                    break
            
            if hw_rx_ts != 0:
                # Convert to nanoseconds (assuming timestamp is in seconds + nanoseconds)
                hw_rx_ns = hw_rx_ts
                rx_timestamps[packet_id] = hw_rx_ns
                print(f"Received packet {packet_id} from {addr[0]} with HW RX timestamp: {hw_rx_ns} ns")
            else:
                print(f"Received packet {packet_id} from {addr[0]} but no hardware timestamp available")
            
            packets_received += 1
            
        except Exception as e:
            print(f"Error receiving packet: {e}")
            break
    
    print(f"\nReceived {packets_received} packets:")
    print("RX timestamps by packet ID:")
    for pid in sorted(rx_timestamps.keys()):
        print(f"Packet {pid}: {rx_timestamps[pid]} ns")
    
    sock.close()

if __name__ == "__main__":
    main()
