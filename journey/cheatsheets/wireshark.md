# Wireshark & tcpdump cheatsheet

## tcpdump

```bash
sudo tcpdump -D                      # list interfaces
sudo tcpdump -i any -c 20            # capture 20 packets
sudo tcpdump -i any port 53          # DNS
sudo tcpdump -i any tcp port 443     # HTTPS
sudo tcpdump -i any -nn              # no name resolution
sudo tcpdump -i any -w capture.pcap  # write pcap
```

## Wireshark display filters

```text
dns
http
tls
tcp.port == 443
udp.port == 53
ip.addr == 192.168.1.10
tcp.flags.syn == 1 && tcp.flags.ack == 0
```

## What to look for

- DNS queries before connections
- TCP handshake (SYN, SYN-ACK, ACK)
- TLS ClientHello/SNI
- Retransmissions/resets
- Unexpected destinations or ports

## Safety

Capture only on systems/networks you own or have permission to monitor.
