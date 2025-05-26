import socket
import struct
import uuid
import time

IP = "10.0.0.11"
PORT = 5000
UUID_LEN = 36
BUFFER_SIZE = 4096

SO_TIMESTAMPING = 37
SOF_TIMESTAMPING_TX_HARDWARE = 0x00000001
SOF_TIMESTAMPING_RX_HARDWARE = 0x00000002
SOF_TIMESTAMPING_RAW_HARDWARE = 0x00000008
SOF_TIMESTAMPING_OPT_ID = 0x00000080



TIMESTAMP_FLAGS = (
	SOF_TIMESTAMPING_RX_HARDWARE |
	SOF_TIMESTAMPING_TX_HARDWARE |
	SOF_TIMESTAMPING_RAW_HARDWARE |
	SOF_TIMESTAMPING_OPT_ID
)

def main():
	# Socket erstellen
	sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
	# Hardware Timestamps aktivieren
	sock.setsockopt(socket.SOL_SOCKET, SO_TIMESTAMPING, TIMESTAMP_FLAGS)
	# Socket binden
	sock.bind((IP, PORT))
	print(f"Listening on ip {IP} port {PORT}...")

	while True:
		# Empfang des Pakets mit Timestamps
		data, ancdata, msg_flags, addr = sock.recvmsg(BUFFER_SIZE, 1024)
		print(data, addr)
		hw_ts = None
		for cmsg_level, cmsg_type, cmsg_data in ancdata:
			if cmsg_level == socket.SOL_SOCKET and cmsg_type == socket.SO_TIMESTAMPING:
				ts_sec, ts_nsec = struct.unpack('qq', cmsg_data)
				hw_ts = ts_sec, ts_nsec
				break

		if hw_ts:
			packet_id = int(buffer.decode())  # assumes buffer is just the packet ID
			hw_ns = hw_ts[0] * int(1e9) + hw_ts[1]
			log_file.write(f"{packet_id},{hw_ns}\n")
			print(f"Received packet {packet_id} with hardware timestamp: {hw_ns} ns")

if __name__ == "__main__":
	main()
