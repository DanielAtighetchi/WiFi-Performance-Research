sudo phc2sys -s /dev/ptp0 -c /dev/ptp1 -m -O 0 &
$PID_1 = $!
sudo phc2sys -s /dev/ptp0 -c CLOCK_REALTIME -m -O 0 &
$PID_2 = $!

# kill processes
