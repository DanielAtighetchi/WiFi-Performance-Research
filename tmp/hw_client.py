import socket
import struct
import time
import os

# Timestamping-Konstanten
SO_TIMESTAMPING = 37
SCM_TIMESTAMPING = 0x25

# Timestamping Flags (aus linux/net_tstamp.h)
SOF_TIMESTAMPING_TX_HARDWARE = 0x00000001
SOF_TIMESTAMPING_RX_HARDWARE = 0x00000002
SOF_TIMESTAMPING_RAW_HARDWARE = 0x00000010
SOF_TIMESTAMPING_SOFTWARE = 0x00000080
SOF_TIMESTAMPING_TX_SOFTWARE = 0x00000020
SOF_TIMESTAMPING_RX_SOFTWARE = 0x00000040

TS_FLAGS = (
    SOF_TIMESTAMPING_TX_HARDWARE |
    SOF_TIMESTAMPING_RX_HARDWARE |
    SOF_TIMESTAMPING_RAW_HARDWARE |
    SOF_TIMESTAMPING_SOFTWARE |
    SOF_TIMESTAMPING_TX_SOFTWARE |
    SOF_TIMESTAMPING_RX_SOFTWARE
)

def run_client(interface='enp8s0', dst_mac='ff:ff:ff:ff:ff:ff', count=5):
    if os.geteuid() != 0:
        raise PermissionError("Bitte als root ausführen (Raw Socket nötig)")

    # Raw Socket auf Layer 2 (Ethernet)
    sock = socket.socket(socket.AF_PACKET, socket.SOCK_RAW)
    sock.setsockopt(socket.SOL_SOCKET, SO_TIMESTAMPING, struct.pack("I", TS_FLAGS))
    sock.bind((interface, 0))

    dst_mac_bytes = bytes.fromhex(dst_mac.replace(":", ""))
    src_mac = sock.getsockname()[4]
    eth_type = b'\x08\x00'  # IPv4-Type

    for i in range(count):
        payload = f"Packet {i}".encode().ljust(46, b'\x00')  # mind. 46 Bytes
        frame = dst_mac_bytes + src_mac + eth_type + payload

        send_time = time.time_ns() / 1e9
        sock.send(frame)
        print(f"[Client] Gesendet @ {send_time:.9f} s")

        # Jetzt nach dem TX-Timestamp suchen (kommt async)
        try:
            sock.settimeout(1)
            data, ancdata, _, _ = sock.recvmsg(65535, 1024)
            for level, typ, cmsg_data in ancdata:
                if level == socket.SOL_SOCKET and typ == SCM_TIMESTAMPING:
                    ts = struct.unpack("qqq", cmsg_data[:24])
                    tx_hw = ts[2]
                    if tx_hw > 0:
                        print(f"[Client] TX HW-Timestamp: {tx_hw / 1e9:.9f} s")
                    else:
                        print("[Client] Kein HW-TX-Timestamp (nur Software?)")
        except socket.timeout:
            print("[Client] Timeout: Kein Timestamp empfangen")

        time.sleep(1)

if __name__ == "__main__":
    # Beispielaufruf
    run_client(interface='enp8s0', dst_mac='00:1b:21:ef:be:45', count=5)


