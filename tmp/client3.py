import socket
import struct
import time
import select

# Constants for timestamping
SO_TIMESTAMPING = 37
SCM_TIMESTAMPING = 0x25

# Timestamping flags
SOF_TIMESTAMPING_TX_HARDWARE = 0x00000001
SOF_TIMESTAMPING_TX_SOFTWARE = 0x00000002
SOF_TIMESTAMPING_RX_HARDWARE = 0x00000004
SOF_TIMESTAMPING_RX_SOFTWARE = 0x00000008
SOF_TIMESTAMPING_SOFTWARE = 0x00000020
SOF_TIMESTAMPING_RAW_HARDWARE = 0x00000080

TS_FLAGS = (
    SOF_TIMESTAMPING_TX_HARDWARE |
    SOF_TIMESTAMPING_TX_SOFTWARE |
    SOF_TIMESTAMPING_SOFTWARE |
    SOF_TIMESTAMPING_RAW_HARDWARE
)

# Ziel-MAC-Adresse (z. B. deines Servers)
dst_mac = bytes.fromhex('00 1b 21 ef be 45') # <--- Anpassen!
src_mac = b'\x00\x1b\x21\xef\xbd\xa2'
eth_type = b'\x08\x00' # IPv4, Dummy
payload = b'Hello with HW timestamp'
eth_frame = dst_mac + src_mac + eth_type + payload

# Erstelle Raw Socket (Layer 2)
sock = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.htons(3))
sock.setsockopt(socket.SOL_SOCKET, SO_TIMESTAMPING, struct.pack('i', TS_FLAGS))
sock.bind(('enp8s0', 0)) # <--- Interface anpassen falls nötig

# Sende Frame
sock.send((dst_mac, 5000), eth_frame)
print("[Client] Paket gesendet, warte auf Timestamp...")

# Auf Timestamp warten (Timeout = 2 Sekunden)
timeout = 2
start = time.time()
timestamp_received = False

while time.time() - start < timeout:
    r, _, _ = select.select([sock], [], [], 0.1)
    if not r:
        continue
    data, ancdata, _, _ = sock.recvmsg(65535, 1024)
    for cmsg_level, cmsg_type, cmsg_data in ancdata:
        if cmsg_level == socket.SOL_SOCKET and cmsg_type == SCM_TIMESTAMPING:
            ts = struct.unpack("qqq", cmsg_data[:24])
            sw_ts = ts[0]
            hw_ts = ts[2]

            if hw_ts != 0:
                print(f"[Client] TX **Hardware** Timestamp: {hw_ts / 1e9:.9f} s")
            elif sw_ts != 0:
                print(f"[Client] TX Software Timestamp (Fallback): {sw_ts / 1e9:.9f} s")
            else:
                print("[Client] Timestamp erhalten, aber leer")
            timestamp_received = True
            break
    if timestamp_received:
        break

if not timestamp_received:
    print("[Client] Kein Timestamp erhalten (Timeout)")

