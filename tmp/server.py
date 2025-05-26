import socket
import time

# Server-IP und Port
server_ip = "10.0.0.2"
server_port = 5000

# Erstelle ein Socket-Objekt
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((server_ip, server_port))
server_socket.listen(1)

print(f"Server läuft auf {server_ip}:{server_port} und wartet auf Verbindungen...")

while True:
	conn, addr = server_socket.accept()
	print(f"Verbindung von {addr}")
	for _ in range(10):
		data = conn.recv(1024)
		if data:
			time_ns = time.time_ns()
			data = data.decode()
			print("Empfangen: ", data)
			time_diff = (time_ns-int(data))/1_000_000
			conn.sendall(str(time_diff).encode("utf-8"))
	conn.close()
