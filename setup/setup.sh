#sudo ip netns add pc
sudo ip netns add client
sudo ip netns add server

#sudo ip link set enp2s0 netns pc
sudo ip link set enp6s0 netns server
sudo ip link set enp8s0 netns client

#sudo ip netns exec pc ip addr add 10.0.0.13/24 dev enp2s0
sudo ip netns exec server ip addr add 10.0.0.11/24 dev enp6s0
sudo ip netns exec client ip addr add 10.0.0.12/24 dev enp8s0

#sudo ip netns exec pc ip link set dev enp2s0 up
sudo ip netns exec server ip link set dev enp6s0 up
sudo ip netns exec client ip link set dev enp8s0 up

sudo ip netns exec server hwstamp_ctl -i enp6s0 -t1 -r1
sudo ip netns exec client hwstamp_ctl -i enp8s0 -t1 -r1

sudo phc2sys -s /dev/ptp0 -c /dev/ptp1 -m -O 0
