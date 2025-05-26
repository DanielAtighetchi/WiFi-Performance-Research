import socket
import time

source_ip = '10.0.0.1'

# Ziel-IP und Port
target_ip = "10.0.0.2"  # Hier die IP der Ziel-Netzwerkkarte eintragen
target_port = 5000

# Erstelle ein Socket-Objekt
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # UDP Socket

client_socket.bind((source_ip, 0))

client_socket.connect((target_ip, target_port))

# Sende die Nachricht
for _ in range(10):
	time_ns = time.time_ns()
	client_socket.sendall(str(time_ns).encode("utf-8"))
	print(f"Nachricht gesendet an {target_ip}:{target_port}\n\n")

	response =  client_socket.recv(1024)
	print("Antwort vom Server: ", response.decode())
# Schließe das Socket
client_socket.close()
