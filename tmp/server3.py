import socket
import struct
import select

# Konstanten für Timestamping
SO_TIMESTAMPING = 37
SCM_TIMESTAMPING = 0x25

# Flags für Empfang
SOF_TIMESTAMPING_RX_HARDWARE = 0x00000004
SOF_TIMESTAMPING_RX_SOFTWARE = 0x00000008
SOF_TIMESTAMPING_SOFTWARE = 0x00000020
SOF_TIMESTAMPING_RAW_HARDWARE = 0x00000080

TS_FLAGS = (
    SOF_TIMESTAMPING_RX_HARDWARE |
    SOF_TIMESTAMPING_RX_SOFTWARE |
    SOF_TIMESTAMPING_SOFTWARE |
    SOF_TIMESTAMPING_RAW_HARDWARE
)

# Raw Socket für Layer 2 (empfängt alles)
sock = socket.socket(socket.AF_PACKET, socket.SOCK_RAW, socket.htons(3))
sock.setsockopt(socket.SOL_SOCKET, SO_TIMESTAMPING, struct.pack('i', TS_FLAGS))
sock.bind(('enp6s0', 5000)) # Interface ggf. anpassen

print("[Server] Warte auf Pakete...")

while True:
    r, _, _ = select.select([sock], [], [], 1.0)
    if not r:
        continue

    data, ancdata, _, addr = sock.recvmsg(65535, 1024)

    print(f"[Server] Paket empfangen von {addr} ({len(data)} Bytes)")

    for cmsg_level, cmsg_type, cmsg_data in ancdata:
        if cmsg_level == socket.SOL_SOCKET and cmsg_type == SCM_TIMESTAMPING:
            ts = struct.unpack("qqq", cmsg_data[:24])
            sw_ts = ts[0]
            hw_ts = ts[2]

            if hw_ts != 0:
                print(f"[Server] RX **Hardware** Timestamp: {hw_ts / 1e9:.9f} s")
            elif sw_ts != 0:
                print(f"[Server] RX Software Timestamp (Fallback): {sw_ts / 1e9:.9f} s")
            else:
                print("[Server] Timestamp empfangen, aber leer")
