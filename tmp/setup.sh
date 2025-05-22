sudo ip addr add 192.168.1.2/24 dev enp6s0
sudo ip addr add 192.168.1.3/24 dev enp8s0

sudo ip netns

sudo ip netns add client
sudo ip netns add server

sudo ip link set enp6s0 netns client
sudo ip link set enp8s0 netns server

sudo ip netns exec server ip a
sudo ip netns exec client ip a

sudo ip netns exec client ip addr add 10.0.0.1/24 dev enp6s0
sudo ip netns exec server ip addr add 10.0.0.2/24 dev enp8s0

sudo ip netns exec client ip link set dev enp6s0 up
sudo ip netns exec server ip link set dev enp8s0 up

sudo ip netns exec client ping 10.0.0.2
sudo ip netns exec server ping 10.0.0.1

sudo ip -all netns del
