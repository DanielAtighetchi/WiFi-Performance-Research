import socket
import struct
import time

IFACE_IP = "10.0.0.11"
PORT = 9999
COUNT = 10

delays = []

def main():
	s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
	s.setsockopt(socket.SOL_SOCKET, 0x25, struct.pack("iii", 0x1 | 0x2, 0, 0)) #TX + RX HW
	s.bind((IFACE_IP, PORT))

	print(f"[Receiver] Listening on {IFACE_IP}:{PORT}...")
	
	for i in range(COUNT):	 
		data, ancdata, _, addr = s.recvmsg(1024, 1024)
		recv_time = time.time()
		
		for level, type_, cmsg_data in ancdata:
			if level == socket.SOL_SOCKET and type_ == 0x25:
				ts = struct.unpack("qq", cmsg_data[:16])
				hw_ts = ts[0] + ts[1] / 1e9
				delay = recv_time - hw_ts
				delays.append(delay)
				print(f"[Receiver] Got '{data.decode()}' | HW TS: {hw_ts:.6f} | Delay: {delay:.6f}")
				break

	print("\n--- Delay Stats ---")
	print(f"Min: {min(delays):.6f} s")
	print(f"Max: {max(delays):.6f} s")
	print(f"Avg: {sum(delays)/len(delays):.6f} s")

if __name__ == "__main__":
	main()
