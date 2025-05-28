import socket
import time

IP = "10.0.0.11"
PORT = 5000

def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    for i in range(5):
        msg = str(i+1).encode()
        sock.sendto(msg, (IP, PORT))
        print(f"Sent: {msg}")
        time.sleep(0.1)
    sock.close()

if __name__ == "__main__":
    main()
