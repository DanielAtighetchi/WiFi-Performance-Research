import socket
import uuid
import time

IP = "10.0.0.11"
PORT = 5000
UUID_LEN = 36

def main():
    # Socket erstellen
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    addr = (IP, PORT)

    for i in range(5):
        # UUID generieren
        pkt_uuid = str(uuid.uuid4())
        message = f"Message {i+1}".ljust(100)

        # Paket erstellen (UUID + Message)
        packet = pkt_uuid.encode() + message.encode()

        # Senden
        sock.sendto(packet, addr)
        print(f"Sent packet with UUID: {pkt_uuid}")
        time.sleep(1)

if __name__ == "__main__":
    main()
