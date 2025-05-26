import socket
import struct
import time

DEST_IP = "10.0.0.11"
SRC_IP = "10.0.0.12"
PORT = 9999
COUNT = 10

def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    s.setsockopt(socket.SOL_SOCKET, 0x25, struct.pack("iii", 0x1 | 0x2, 0, 0)) #TX + RX HW
    s.bind((SRC_IP, 0))

    for i in range(COUNT):
    	send_time = time.time()
    	message = f"msg{i}".encode()
    	s.sendto(message, (DEST_IP, PORT))
    	print(f"[Sender] Sent '{message.decode()}' at {send_time:.6f}")
    	time.sleep(0.5)

if __name__ == "__main__":
    main()
