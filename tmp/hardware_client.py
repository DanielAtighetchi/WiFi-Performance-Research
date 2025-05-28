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
    SOF_TIMESTAMPING_TX_HARDWARE |
    SOF_TIMESTAMPING_RAW_HARDWARE |
    SOF_TIMESTAMPING_OPT_ID
)

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.setsockopt(socket.SOL_SOCKET, SO_TIMESTAMPING, TIMESTAMP_FLAGS)
    
    # Store transmission timestamps
    tx_timestamps = {}
    
    print(f"Sending 5 packets to {IP}:{PORT}")
    
    # Send 5 packets
    for packet_id in range(1, 6):
        # Send packet with ID in payload
        message = str(packet_id).encode()
        sock.sendto(message, (IP, PORT))
        print(f"Sent packet {packet_id}")
        
        # Try to receive transmission timestamp
        try:
            sock.settimeout(1)  # Short timeout for TX timestamp
            data, ancdata, msg_flags, addr = sock.recvmsg(0, 1024)
            
            # Process ancillary data for TX timestamp
            for cmsg_level, cmsg_type, cmsg_data in ancdata:
                if cmsg_level == socket.SOL_SOCKET and cmsg_type == SO_TIMESTAMPING:
                    # Extract timestamps (software, hw_tx, hw_rx)
                    ts = struct.unpack('qqq', cmsg_data[:24])
                    hw_tx_ts = ts[1], ts[2]  # Hardware TX timestamp
                    
                    if hw_tx_ts[0] != 0 or hw_tx_ts[1] != 0:
                        hw_tx_ns = hw_tx_ts[0] * int(1e9) + hw_tx_ts[1]
                        tx_timestamps[packet_id] = hw_tx_ns
                        print(f"TX timestamp for packet {packet_id}: {hw_tx_ns} ns")
                    break
        except socket.timeout:
            print(f"No TX timestamp received for packet {packet_id}")
        except Exception as e:
            print(f"Error receiving TX timestamp: {e}")
        
        time.sleep(1)  # Small delay between packets
    
    sock.settimeout(None)  # Remove timeout
    print("\nTransmission timestamps collected:")
    for pid, ts in tx_timestamps.items():
        print(f"Packet {pid}: {ts} ns")
    
    sock.close()

if __name__ == "__main__":
    main()
