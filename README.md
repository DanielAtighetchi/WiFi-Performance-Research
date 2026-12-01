# Experimental Performance Analysis of Wi-Fi Connections

**Bachelor Research Project · University of Stuttgart · Institute of Parallel and Distributed Systems (IPVS)**

April–October 2025 | Computer networking · Linux systems programming · Experimental performance evaluation

A collaborative research project investigating how wireless network configurations affect latency and throughput in IEEE 802.11 networks, with a wired Ethernet baseline. The work combines hardware-timestamped UDP measurements, packet-level analysis and controlled experiments to characterize performance for latency-sensitive applications.

> **Research data notice:** Raw packet captures are intentionally excluded for privacy. This repository retains the research code, measurement logs, derived results, paper and presentation. Start with the documents and selected source files below; a full clone is not necessary.

## Research documents

| Document | Description |
| --- | --- |
| [Research paper (PDF)](WiFi_Research_Project.pdf) | Complete 56-page report: experimental design, evaluation and conclusions |
| [Final presentation (PDF)](WiFi_Research_Presentation.pdf) | 31-slide presentation of the methodology and findings (German) |

## Experimental setup

The testbed used a Linux host with two Intel I210 Gigabit Ethernet NICs, two ASUS RT-AX53U dual-band routers and a ThinkPad in wireless monitor mode. One router operated in wireless router mode and the other as a media bridge. The Ethernet connection served as a wired reference.

| Wireless testbed | Ethernet reference |
| --- | --- |
| ![Wireless experimental setup](Diagrams/Aufbau_Wifi.png) | ![Wired experimental setup](Diagrams/Aufbau_Cable.png) |

### Measurement methodology

- **One-way latency:** custom C UDP sender and receiver programs use Linux socket hardware timestamping (`SO_TIMESTAMPING`). Separate network namespaces isolate the sending and receiving NICs; IEEE 1588 Precision Time Protocol (PTP) and `phc2sys` synchronize their hardware clocks.
- **Packet correlation:** packet IDs connect transmit and receive timestamps in CSV logs. One-way latency is the receive timestamp minus the transmit timestamp. The default transmission interval is 1 ms.
- **Throughput:** iPerf3 measures UDP receiver bitrate over 60-second runs, sampled in one-second intervals. Custom C throughput programs support multicast and broadcast tests.
- **Wireless analysis:** Wireshark monitor-mode captures and Python/Scapy analysis examine 802.11 frames and retransmissions; pandas, NumPy and Matplotlib support data processing and visualization.

## Experimental parameters

Each parameter was varied independently against a default configuration to isolate its influence.

| Parameter | Evaluated configurations |
| --- | --- |
| Network standards | Wi-Fi 4 (802.11n), Wi-Fi 5 (802.11ac), Wi-Fi 6 (802.11ax), wired Gigabit Ethernet |
| Frequency bands | 2.4 GHz and 5 GHz |
| Channel width | 20, 40 and 80 MHz, where supported |
| Router separation | 0, 2, 5 and 10 m |
| Beacon interval | 20, 100 and 1,000 ms |
| Packet payload | Multiple sizes; 100 bytes by default |
| Addressing | Unicast, multicast, broadcast |
| Security | Open, WPA2, WPA3, where supported |
| Additional devices | 0–4 passive devices; 0, 2 or 4 active devices generating HTTP traffic |

Baseline settings were 100-byte payloads, a 100 ms beacon interval, 2 m separation, unicast, no encryption and no additional devices. Default channel widths were 40 MHz for 2.4 GHz and 80 MHz for 5 GHz.

## Selected results

### Wired versus wireless baseline

| Measurement | 1 Gbit/s Ethernet | Wi-Fi 6 (5 GHz) |
| --- | ---: | ---: |
| Median one-way latency | 4.06 µs | 0.56 ms |
| Average UDP receiver throughput | 953 Mbit/s | 547 Mbit/s |

The wireless median was approximately 138 times the wired median in the measured baseline. Both connections delivered relatively stable throughput over the 60-second runs. These are measurements of the specific testbed, not universal limits of either standard.

### Impact of channel width

| Channel width | Wi-Fi 5 (5 GHz) | Wi-Fi 6 (5 GHz) |
| --- | ---: | ---: |
| 20 MHz | 173 Mbit/s | 257 Mbit/s |
| 40 MHz | 346 Mbit/s | 488 Mbit/s |
| 80 MHz | 543 Mbit/s | 544 Mbit/s |

Throughput increased with channel width, but the gains diminished at 80 MHz in the tested configuration.

### Impact of additional active devices

| Active devices | Wi-Fi 5 median latency (5 GHz) | Wi-Fi 6 median latency (5 GHz) |
| --- | ---: | ---: |
| 0 | 0.53 ms | 0.56 ms |
| 2 | 5.14 ms | 1.48 ms |
| 4 | 5.27 ms | 3.74 ms |

Active devices substantially increased latency and reduced throughput. Wi-Fi 6 exhibited lower median latency than Wi-Fi 5 under the tested active-device loads.

### Other findings

- In the tested Wi-Fi 6 5 GHz configuration, unicast achieved 547 Mbit/s, whereas multicast and broadcast achieved approximately 5 Mbit/s each. Packet captures showed that the routers used fixed basic rates for multicast and broadcast.
- Throughput declined with increased router separation; shorter beacon intervals also reduced throughput, particularly on 2.4 GHz.
- Encryption had a comparatively small effect on throughput in most tested configurations, although latency varied with security settings.
- Retransmissions did not consistently explain the largest latency observations in this testbed.

See the [paper](WiFi_Research_Project.pdf), sections 5.1 and 5.2 (especially figures 5.1–5.2, 5.22–5.24, 5.26 and 5.28), for the full results and analysis.

## Repository structure

For a quick code review, start with [the UDP sender](scripts/unicast/sender.c), [the UDP receiver](scripts/unicast/receiver.c), [timestamp and capture analysis utilities](scripts/diagrams/scripts/utils/data.py), and [channel-width plotting](scripts/diagrams/throughput_bandwidth.py). These illustrate the measurement-to-analysis workflow.

| Path | Purpose |
| --- | --- |
| [setup/](setup/) | Linux network namespaces, NIC setup and PTP clock synchronization |
| [scripts/unicast/](scripts/unicast/) | Hardware-timestamped UDP sender/receiver |
| [scripts/custom_unicast/](scripts/custom_unicast/) | Additional unicast implementation |
| [scripts/multicast/](scripts/multicast/) | Multicast measurement and throughput programs |
| [scripts/broadcast/](scripts/broadcast/) | Broadcast measurement and throughput programs |
| [scripts/diagrams/](scripts/diagrams/) | Python analysis and figure generation |
| [scripts/diagrams/plots/](scripts/diagrams/plots/) | Saved statistical and throughput plots |
| [scripts/iperf_commands.txt](scripts/iperf_commands.txt) | iPerf3 measurement commands |
| [Diagrams/](Diagrams/) | Testbed topology diagrams |
| `data/`, `data_mesh/`, `tmp_data/` | Retained measurement logs and intermediate research artifacts; raw packet captures excluded |

### Selected saved figures

- [Channel width versus throughput](scripts/diagrams/plots/throughput/throughput_vs_channel_width.pdf)
- [Throughput versus distance](scripts/diagrams/plots/throughput/throughput_vs_distance.pdf)
- [Addressing mode versus throughput](scripts/diagrams/plots/throughput/throughput_wifi_address.pdf)
- [Active devices versus throughput](scripts/diagrams/plots/throughput/throughput_vs_devices_active.pdf)

## Technologies and reproduction notes

**C · Python · Bash · Linux network namespaces · UDP sockets · IEEE 802.11 · IEEE 1588 PTP · iPerf3 · Wireshark · Scapy · pandas · NumPy · Matplotlib**

The source and retained research artifacts are available for inspection. Capture-dependent analysis scripts require separately obtained, authorized packet captures; those captures are not distributed with this repository. Reproducing physical measurements requires compatible NICs with hardware timestamp support, synchronized PTP clocks, appropriate router hardware, a Linux environment and authorized access to an isolated test network. The setup scripts contain testbed-specific interface names and privileged network configuration commands; review and adapt them before use. They should not be run blindly on a production network.

The paper discusses hardware and space constraints (including a 10 m maximum separation and 80 MHz maximum tested channel width). Its findings are specific to the tested environment. Future work includes broader hardware coverage, Wi-Fi 7, mobility, interference and further latency/throughput bottleneck analysis. The hardware experiments have not been independently rerun during this repository documentation update.

## Authors and academic supervision

Collaborative bachelor research project by Adrian Sobusiak, **Daniel Atighetchi**, Frederik Kohnle, Maximilian Nezic and Thi Trang Anh Vu.

- **Institute:** Institute of Parallel and Distributed Systems (IPVS), University of Stuttgart
- **Examiner:** Prof. Dr. Christian Becker
- **Supervisor:** Jona Herrmann
- **Project period:** April 16 – October 16, 2025

## Data and publication notice

This is a personal copy of the university group research project. Raw `.pcap`, `.pcapng` and `.cap` files have been excluded from the current tree and rewritten main-branch history because wireless captures may include device identifiers and traffic from other devices. The original university repository is unchanged. Measurement logs, derived figures and the research documents are retained; their publication permissions and privacy have not been comprehensively verified. No project-wide license was found in the imported repository. This copy does not grant a new license or imply that individual group contributions were solely authored by the account owner.
