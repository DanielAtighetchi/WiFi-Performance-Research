import socket
import struct

if not hasattr(socket, "SO_TIMESTAMPING"):
    socket.SO_TIMESTAMPING = 37

SOF_TIMESTAMPING_RX_HARDWARE = 0x00000040
SOF_TIMESTAMPING_RAW_HARDWARE = 0x00000200
SOF_TIMESTAMPING_SOFTWARE    = 0x00000001
SOF_TIMESTAMPING_RX_SOFTWARE = 0x00000020

IP = "10.0.0.11"
PORT = 5000
BUFFER_SIZE = 4096

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    # TEST 1: Hardware only
    #flags = (SOF_TIMESTAMPING_RX_HARDWARE | SOF_TIMESTAMPING_RAW_HARDWARE)
    flags = SOF_TIMESTAMPING_RX_HARDWARE
    
    # TEST 2: Software only  
    #flags = (SOF_TIMESTAMPING_RX_SOFTWARE | SOF_TIMESTAMPING_SOFTWARE)
    
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_TIMESTAMPING, flags)
    sock.bind((IP, PORT))
    print(f"Listening on {IP}:{PORT}...")
    print(f"Flags: 0x{flags:08x}")

    for _ in range(5):
        data, ancdata, flags, addr = sock.recvmsg(BUFFER_SIZE, 1024)
        print(f"\nReceived: {data} from {addr}")
        
        for cmsg_level, cmsg_type, cmsg_data in ancdata:
            if (cmsg_level == socket.SOL_SOCKET and
                cmsg_type == socket.SO_TIMESTAMPING):
                
                print(f"Timestamp data length: {len(cmsg_data)} bytes")
                print(f"All bytes: {cmsg_data.hex()}")
                
                # Show which 8-byte chunks are non-zero
                for i in range(0, len(cmsg_data), 8):
                    chunk = cmsg_data[i:i+8]
                    is_zero = all(b == 0 for b in chunk)
                    print(f"  Bytes {i:2d}-{i+7:2d}: {chunk.hex()} {'(zero)' if is_zero else '(NON-ZERO)'}")
                
                # Extract the last 16 bytes (where your timestamps are)
                if len(cmsg_data) >= 48:
                    sw_ts = struct.unpack('q', cmsg_data[32:40])[0]  # Software timestamp
                    hw_ts = struct.unpack('q', cmsg_data[40:48])[0]  # Hardware timestamp nanoseconds
                    
                    print(f" Hardware timestamp seconds: {sw_ts} s {'(zero)' if sw_ts == 0 else '(NON-ZERO)'}")
                    print(f" Hardware timestamp nanoseconds: {hw_ts} ns {'(zero)' if hw_ts == 0 else '(NON-ZERO)'}")

    sock.close()

if __name__ == "__main__":
    main()
