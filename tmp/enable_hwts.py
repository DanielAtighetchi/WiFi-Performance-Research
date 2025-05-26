import socket
import fcntl
import struct
import ctypes

SIOCSHWTSTAMP = 0x89b0
HWTSTAMP_TX_ON = 1
HWTSTAMP_FILTER_ALL = 1

class HWTSTAMP_CONFIG(ctypes.Structure):
    _fields_ = [
        ('flags', ctypes.c_int),
        ('tx_type', ctypes.c_int),
        ('rx_filter', ctypes.c_int)
    ]

ifname = b'enp8s0'

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
cfg = HWTSTAMP_CONFIG(0, HWTSTAMP_TX_ON, HWTSTAMP_FILTER_ALL)
ifr = struct.pack('16sP', ifname, ctypes.addressof(cfg))

fcntl.ioctl(sock, SIOCSHWTSTAMP, ifr)

print("Hardware timestamping enabled on", ifname.decode())
