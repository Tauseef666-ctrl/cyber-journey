# Lesson 01 — How Networks Actually Work

> Networking is just two computers agreeing on how to send bytes. Everything else is
> detail — and the details are where attackers live.

**Time:** 60–90 minutes including the lab  
**Prerequisite:** none  
**You will be able to:** explain what happens when you open a website, read a
connection's five parts, reason about TCP vs UDP, and name one attack at each layer.

---

## 1. The one analogy to rule them all

Think of a network conversation as **mail sent between two apartment buildings**.

| Real thing | Network thing | What it means |
|---|---|---|
| Building address | **IP address** | Where a host lives on the network |
| Apartment number | **Port** | Which service inside the host |
| Language of the letter | **Protocol** | Rules both sides agree on (HTTP, DNS…) |
| Mailroom label | **MAC address** | Local, hardware-level delivery address |
| City post office | **Router** | Moves traffic between networks |
| Phone book | **DNS** | Turns a name into an IP address |
| Registered mail with tracking | **TCP** | Reliable, ordered, acknowledged |
| Postcard | **UDP** | Fast, no guarantee |
| Sealed envelope | **TLS** | Confidentiality + integrity |
| Security guard at the lobby | **Firewall** | Allows or blocks traffic by rule |

Almost every networking concept fits this picture. When you're confused, ask:
**"Which building, which apartment, which language, and who is carrying it?"**

---

## 2. The cast: hosts, switches, routers

- **Host** — any device with an IP: laptop, phone, server, printer, container.
- **NIC** — network interface card; the door. Has a MAC address.
- **Switch** — connects devices inside one LAN. Learns which MAC is on which port,
  forwards frames only where needed. Operates at **Layer 2**.
- **Router** — connects different networks (your LAN to the internet). Chooses the next
  hop using IP addresses. Operates at **Layer 3**.
- **Modem/ONT** — converts your ISP's medium to Ethernet.
- **ISP** — the network that carries your traffic to the rest of the internet.
- **LAN vs WAN** — local network vs wide-area network (the internet is the biggest WAN).
- **Client/server** — one asks, one answers. **Peer-to-peer** — both can do either.

Other devices you'll meet:

| Device | Layer | Job | Security relevance |
|---|---|---|---|
| Hub | 1 | Repeats bits to everyone | Everyone sees everything; obsolete |
| Switch | 2 | Forwards frames by MAC | VLANs, port security, ARP inspection |
| Router | 3 | Routes packets between networks | ACLs, NAT, segmentation |
| Firewall | 3–7 | Allows/denies flows | The main choke point |
| IDS | 3–7 | Detects suspicious traffic | Alerts, doesn't block |
| IPS | 3–7 | Detects and blocks | Inline, can drop |
| WAF | 7 | Protects web apps | Blocks SQLi/XSS patterns |
| Proxy | 7 | Intermediary for requests | Visibility, filtering, anonymity |
| Load balancer | 4–7 | Distributes traffic | Health checks, TLS termination |
| VPN | 3–7 | Encrypted tunnel | Remote access, privacy |

**Key idea:** every one of these is also a place where logs are born. A SOC analyst
reads what these devices saw.

---

## 3. Layers: the postal system inside the postal system

Networks are built in layers so each part can be replaced without rewriting the rest.
The classic model is **OSI** (7 layers); the practical model is **TCP/IP** (4 layers).

| OSI # | Layer | Job | Examples | Attack example |
|---|---|---|---|---|
| 7 | Application | What the user/app wants | HTTP, DNS, SSH, SMTP | Phishing, SQL injection |
| 6 | Presentation | Encoding, encryption, compression | TLS, JPEG, UTF-8 | TLS downgrade, malformed data |
| 5 | Session | Start/stop conversations | RPC, NetBIOS | Session hijacking |
| 4 | Transport | End-to-end delivery, ports | TCP, UDP, QUIC | SYN flood, port scan |
| 3 | Network | Logical addressing, routing | IP, ICMP, IPsec | IP spoofing, ICMP redirect |
| 2 | Data link | Local delivery, MAC, framing | Ethernet, Wi-Fi, ARP | ARP poisoning, VLAN hopping |
| 1 | Physical | Bits on a medium | Cable, fiber, radio | Cable tap, rogue device |

**TCP/IP mapping:**

- Application = OSI 5 + 6 + 7
- Transport = OSI 4
- Internet = OSI 3
- Network access/link = OSI 1 + 2

Mnemonics: **"Please Do Not Throw Sausage Pizza Away"** (bottom-up) or **"All People
Seem To Need Data Processing"** (top-down). Pick one; don't worship it.

### Encapsulation: each layer adds an envelope

When you send data:

```
Your data
  → + TCP header        = segment      (ports, sequence, flags)
  → + IP header         = packet       (source/dest IP, TTL)
  → + Ethernet header   = frame        (source/dest MAC, EtherType)
  → bits on the wire
```

The receiver strips them in reverse. Like putting a letter in an envelope, then a
mailing box, then a truck, then a plane — each layer only reads its own label.

**Why this matters for security:** an attack can target any envelope. A firewall that
only inspects IP addresses misses an HTTP attack inside. A WAF that only reads HTTP
misses a DNS tunnel. **Visibility at one layer is not visibility at all layers.**

---

## 4. Three kinds of address (and why attackers love the confusion)

### 4.1 MAC address — the local label

- 48 bits, written `aa:bb:cc:dd:ee:ff`.
- First 24 bits = vendor (OUI); last 24 = interface.
- Used **only inside a local network** to deliver a frame to the next hop.
- Broadcast MAC: `ff:ff:ff:ff:ff:ff`.
- **Spoofable.** Changing it is one command. Never treat a MAC as identity.

### 4.2 IP address — the routable address

- IPv4: 32 bits, dotted decimal, e.g. `192.168.1.23`.
- IPv6: 128 bits, eight groups of hex, e.g. `2001:db8:85a3::8a2e:370:7334`.
- Assigned by DHCP, static config, or SLAAC (IPv6).
- **Packets are routed by IP**, not MAC, across the internet.

**Special IPv4 ranges you must know:**

| Range | Name | Use |
|---|---|---|
| `10.0.0.0/8` | Private (RFC 1918) | Home/office LANs, VPNs |
| `172.16.0.0/12` | Private | Docker, corporate networks |
| `192.168.0.0/16` | Private | Home routers |
| `127.0.0.0/8` | Loopback | `localhost` — never leaves the host |
| `169.254.0.0/16` | Link-local | DHCP failed; self-assigned |
| `100.64.0.0/10` | CGNAT | Carrier-grade NAT |
| `224.0.0.0/4` | Multicast | One-to-many |
| `0.0.0.0/0` | "Any" | Default route / all networks |

**IPv6 quick facts:**

- `::` can replace one run of zeros (only once).
- `fe80::/10` = link-local (like IPv4 169.254).
- `2000::/3` = global unicast.
- NDP (Neighbor Discovery) replaces ARP.
- No broadcast; multicast instead.
- NAT is not required (there are enough addresses); firewalls still matter.

### 4.3 Port — the apartment number

A host has one IP but many services. Ports separate them.

| Range | Name | Examples |
|---|---|---|
| 0–1023 | Well-known | 22 SSH, 53 DNS, 80 HTTP, 443 HTTPS |
| 1024–49151 | Registered | 3306 MySQL, 3389 RDP, 8080 HTTP-alt |
| 49152–65535 | Ephemeral | Client-side source ports chosen per connection |

**Common ports (learn the pattern, not the list):**

| Port | Protocol | Service |
|---|---|---|
| 20/21 | TCP | FTP data/control (plaintext — avoid) |
| 22 | TCP | SSH |
| 23 | TCP | Telnet (plaintext — avoid) |
| 25 | TCP | SMTP |
| 53 | UDP/TCP | DNS |
| 67/68 | UDP | DHCP server/client |
| 80 | TCP | HTTP |
| 110 | TCP | POP3 |
| 123 | UDP | NTP |
| 143 | TCP | IMAP |
| 161/162 | UDP | SNMP |
| 389 | TCP | LDAP |
| 443 | TCP/UDP | HTTPS (TCP) / HTTP3 (UDP) |
| 445 | TCP | SMB |
| 514 | UDP | Syslog |
| 1433 | TCP | Microsoft SQL Server |
| 3306 | TCP | MySQL |
| 3389 | TCP | RDP |
| 5432 | TCP | PostgreSQL |
| 6379 | TCP | Redis |
| 8080 | TCP | HTTP alternative |

**The socket / five-tuple** is the identity of one conversation:

```
(source IP, source port, destination IP, destination port, protocol)
```

Example:

```
192.168.1.23:51544  →  93.184.216.34:443  TCP
```

Your side uses a random high source port. The server side uses 443. A server can handle
thousands of conversations because each client has a different five-tuple.

### 4.4 NAT — the receptionist

**Network Address Translation** lets many private hosts share one public IP.

- **SNAT / PAT** — rewrite the source IP:port as traffic leaves. The router remembers
  the mapping so replies come back to the right host.
- **DNAT / port forwarding** — rewrite the destination, e.g. public `:8080` → internal
  `192.168.1.50:80`.
- **CGNAT** — your ISP does NAT too; you may not have a public IPv4 at all.

**NAT is not a firewall.** It hides internal addresses by accident, but it does not
inspect intent, stop outbound malware, or replace rules. Treat it as bookkeeping.

---

## 5. The protocols that do the work

### 5.1 TCP — registered mail

TCP gives you a **reliable, ordered byte stream**:

1. **SYN** — client: "I want to talk; my sequence number is X."
2. **SYN-ACK** — server: "OK; my sequence number is Y; I acknowledge X+1."
3. **ACK** — client: "Acknowledged Y+1."

Then data flows. Every byte is sequenced and acknowledged; lost data is retransmitted.
The connection ends with **FIN/ACK** exchanges (or a rude **RST**).

**Flags you'll see in Wireshark:** SYN, ACK, FIN, RST, PSH, URG. Sequence and
acknowledgment numbers are how TCP knows what was received.

**Security relevance:**

- **SYN flood** — attacker sends many SYNs, never completes the handshake; the server's
  connection table fills. Defense: SYN cookies, rate limits, upstream scrubbing.
- **SYN scan** — send SYN, never finish; a SYN-ACK means the port is open, a RST means
  closed. This is the basis of `nmap -sS`.
- **Session hijacking** — if an attacker can predict/steal sequence numbers, they can
  inject into a connection. TLS and randomization make this much harder.

### 5.2 UDP — postcards

No handshake, no ordering, no retransmission. You send a datagram and hope.

Used by DNS, DHCP, NTP, SNMP, VoIP, video, and QUIC/HTTP3. Fast and cheap; easy to
spoof the source address. **UDP amplification** attacks (DNS, NTP, memcached) abuse
this: send a small spoofed request, get a huge reply sent to the victim.

### 5.3 DNS — the phone book (and a favorite attack surface)

DNS turns `example.com` into an IP.

**Resolution path:**

1. Stub resolver on your machine asks a **recursive resolver** (ISP, `1.1.1.1`,
   `8.8.8.8`, or your router).
2. If not cached, the resolver asks a **root server** → **TLD server** (`.com`) →
   **authoritative server** for the domain.
3. The answer is cached for its **TTL**.

**Record types:**

| Type | Meaning |
|---|---|
| A | IPv4 address |
| AAAA | IPv6 address |
| CNAME | Alias to another name |
| MX | Mail server |
| TXT | Arbitrary text (SPF, DKIM, verification) |
| NS | Authoritative name servers |
| SOA | Zone metadata |
| PTR | Reverse lookup (IP → name) |
| SRV | Service location |
| CAA | Which CAs may issue certs |

**Ports:** DNS usually UDP/53, falls back to TCP/53 for large answers and zone
transfers. DoT = TCP/853; DoH = HTTPS/443; DoQ = QUIC.

**Security issues:**

- **Spoofing/cache poisoning** — inject a fake answer; DNSSEC helps, adoption is uneven.
- **Tunneling/exfiltration** — encode data in long subdomains and TXT records.
- **DGA** — malware generates random domains; detect by entropy and NXDOMAIN spikes.
- **Visibility** — plaintext DNS reveals what users visit; DoH/DoT hide it from the
  network (good for privacy, bad for monitoring — use endpoint telemetry).
- **Typosquatting** — `examp1e.com` with a fake login page.

### 5.4 DHCP — the front desk hands out addresses

**DORA:** Discover → Offer → Request → Ack. Server UDP/67, client UDP/68. It also
provides the default gateway, DNS servers, and lease time.

**Attacks:** rogue DHCP server (hands out a malicious gateway/DNS), DHCP starvation
(exhaust the pool), DHCP spoofing. **Defenses:** DHCP snooping, port security, trusted
ports.

### 5.5 ARP — "who has this IP?"

Inside a LAN, a host needs a MAC to send a frame to an IP. ARP asks by broadcast:
"Who has 192.168.1.1? Tell 192.168.1.23." The owner replies with its MAC. The result is
cached (`ip neigh`).

**ARP has no authentication.** An attacker can answer for someone else's IP:

- **ARP spoofing / poisoning** → traffic goes through the attacker → **MITM**.
- **Defenses:** dynamic ARP inspection (DAI), static entries, segmentation, monitoring
  for one IP with two MACs.

### 5.6 ICMP — the network's error channel

Used by `ping` (echo request/reply) and `traceroute` (TTL exceeded messages). It also
reports "destination unreachable" and "time exceeded."

**Security:** ICMP can reveal host liveness and topology; it can be blocked, rate-limited,
or abused for tunneling/covert channels. "Ping fails" does **not** mean "host is down" —
ICMP is often filtered.

### 5.7 HTTP, HTTPS, and TLS — the language of the web

**HTTP** is a request/response text protocol:

```
GET /index.html HTTP/1.1
Host: example.com
User-Agent: Mozilla/5.0
Accept: text/html
Cookie: session=abc123

```

Response:

```
HTTP/1.1 200 OK
Content-Type: text/html
Content-Length: 1256
Set-Cookie: session=def456; Secure; HttpOnly

<html>…
```

- **Methods:** GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS.
- **Status codes:** 2xx success, 3xx redirect, 4xx client error, 5xx server error.
- **Headers** carry metadata: `Host`, `Authorization`, `Cookie`, `Content-Type`,
  `Content-Length`, `Set-Cookie`, `Cache-Control`, `Strict-Transport-Security`.
- **HTTP/1.1** keeps connections alive; **HTTP/2** multiplexes streams over one TCP
  connection; **HTTP/3** uses QUIC over UDP.

**HTTPS = HTTP over TLS.** TLS provides:

- **Confidentiality** — encryption.
- **Integrity** — tamper detection.
- **Authentication** — the server proves it controls the certificate's private key.

**TLS handshake, simplified (TLS 1.3):**

1. Client says hello, lists cipher suites, sends key share, SNI (hostname).
2. Server picks parameters, sends its certificate chain and key share.
3. Both derive session keys; client verifies the certificate chain against trusted CAs.
4. Encrypted HTTP flows.

**What HTTPS does not do:** it does not make a site trustworthy, prevent phishing, stop
malware, hide the destination IP, or protect a compromised server. A padlock means
"encrypted," not "safe."

---

## 6. The journey of `https://example.com`

This is the single most useful thing to be able to narrate.

1. **Parse the URL** — scheme `https`, host `example.com`, port 443, path `/`.
2. **DNS** — resolver returns an A/AAAA record (an IP; addresses change, so don't
   memorize them). UDP/53 usually.
3. **Route** — the OS checks its routing table. If the destination is not local, send to
   the default gateway.
4. **ARP** — find the gateway's MAC on the local link (or use the cached entry).
5. **TCP handshake** — SYN → SYN-ACK → ACK to the resolved IP on port 443.
6. **TLS handshake** — certificate, key exchange, cipher negotiation, encrypted channel.
7. **HTTP request** — `GET / HTTP/1.1` with `Host: example.com`, cookies, headers.
8. **Server response** — status, headers, HTML.
9. **Browser** — parses HTML, fetches CSS/JS/images (more connections), renders.
10. **Teardown** — idle connections close; FIN/ACK or RST.

At every step, something can go wrong or be attacked:

| Step | Attack | Control |
|---|---|---|
| DNS | poisoning, spoofing, typosquatting | DNSSEC, DoH/DoT, monitoring |
| ARP | spoofing, MITM | DAI, segmentation |
| TCP | SYN flood, scan | SYN cookies, firewall, IDS |
| TLS | downgrade, fake cert | TLS 1.3, HSTS, cert pinning |
| HTTP | injection, XSS, credential theft | WAF, CSP, input validation |
| Browser | malicious JS, phishing | patching, EDR, awareness |

---

## 7. The security lens

### Three questions for any system

1. **What are the assets?** (data, accounts, availability, reputation)
2. **Who can reach them?** (network paths, users, APIs, supply chain)
3. **What does normal look like?** (baseline volumes, ports, users, times)

### Core principles (preview of Module 2)

- **CIA triad** — Confidentiality, Integrity, Availability.
- **AAA** — Authentication, Authorization, Accounting.
- **Least privilege** — give the minimum access needed.
- **Defense in depth** — multiple independent controls.
- **Trust boundaries** — where data crosses from less to more trusted zones.
- **Attack surface** — every open port, service, account, API and human is surface.
- **Assume breach** — design so one failure doesn't expose everything.

### Attack map by layer

| Layer | Attack | What it looks like | Defense |
|---|---|---|---|
| 1 | Cable tap, rogue device | Physical access, unknown switch port | Port security, locks, 802.1X |
| 2 | ARP poisoning | One IP → two MACs; traffic rerouted | DAI, segmentation, monitoring |
| 2 | VLAN hopping | Frames crossing VLAN boundaries | Disable trunk autoconfig, prune VLANs |
| 3 | IP spoofing | Source IP not matching path | Ingress/egress filtering (BCP38) |
| 3 | ICMP redirect | Router tells host to use attacker gateway | Disable redirects, segmentation |
| 4 | Port scan | Many ports from one source in seconds | Firewall, IDS, rate limits |
| 4 | SYN flood | Many half-open connections | SYN cookies, scrubbing |
| 5–7 | DNS poisoning | Wrong IP for a name | DNSSEC, trusted resolvers, monitoring |
| 5–7 | TLS downgrade/fake cert | Invalid chain, old TLS | TLS 1.3, HSTS, pinning |
| 7 | Phishing | Credential harvest page | MFA, awareness, email filtering |
| 7 | Injection/XSS | Malicious input reflected/executed | Validation, CSP, WAF |

### What "normal" looks like

A baseline is not a feeling. It is a written record of:

- which hosts exist and what they run;
- which ports listen and which should;
- which users log in, from where, when;
- typical DNS queries, destinations, volumes and times;
- what changes are expected (patch window, backup, deploy).

**Detection is the comparison of observed behavior against a baseline, with context.**
That's the entire capstone in one sentence.

---

## 8. Lab

Do **`labs/lab-01-network-basics.md`**. It takes 45–60 minutes and only touches your own
machine. You'll inspect interfaces, routes, listeners, DNS, a real TLS certificate, and
write your first baseline.

---

## 9. Quiz (no notes)

1. A switch primarily works at which OSI layer? A router?
2. What are the five parts of a connection's identity?
3. Put the TCP handshake in order and name the flags.
4. Give one real use for TCP and one for UDP.
5. What does DNS do, and name one security risk.
6. What does NAT do — and what does it **not** do?
7. Explain ARP spoofing in one sentence.
8. How many usable IPv4 addresses are in `192.168.1.0/24`? What is the broadcast address?
9. HTTPS protects which two properties? Name one thing it does **not** protect.
10. A server shows many connections in `SYN_RECV` from one IP. What is likely happening,
    which log/tool would you check, and what is your first defensive action?

---

## 10. Cheat sheet

```
ip -brief addr        # interfaces + IPs
ip route              # routing table + default gateway
ip neigh              # ARP cache
ss -tuln              # listening TCP/UDP ports
dig example.com A     # DNS lookup
curl -v https://…     # see DNS → TCP → TLS → HTTP
openssl s_client …    # inspect a TLS certificate

5-tuple = srcIP srcPort dstIP dstPort protocol
Private: 10/8, 172.16/12, 192.168/16
Loopback: 127.0.0.0/8   Link-local: 169.254/16
TCP handshake: SYN → SYN-ACK → ACK
```

**Beginner traps:**

- "IP = identity" — NAT, proxies and VPNs break this.
- "HTTPS = safe" — it means encrypted, not honest.
- "NAT = firewall" — no.
- "Ping fails = host down" — ICMP may be blocked.
- "Port 443 = secure" — any service can listen there.
- "MAC is permanent" — it is spoofable.
- "DNS is just names" — it is a control plane and an exfiltration channel.

---

## Answers (don't peek until you've tried)

1. Switch = Layer 2 (data link); router = Layer 3 (network).
2. Source IP, source port, destination IP, destination port, protocol.
3. SYN → SYN-ACK → ACK.
4. TCP: web/SSH/file transfer where order matters. UDP: DNS/DHCP/VoIP/video where
   speed and low overhead matter.
5. DNS maps names to IPs (and other records). Risks include spoofing/cache poisoning,
   tunneling/exfiltration, DGA, and loss of visibility with DoH.
6. NAT translates addresses/ports between private and public networks. It is **not** a
   firewall and does not inspect or block malicious traffic.
7. An attacker replies to ARP requests with their own MAC for someone else's IP, so
   traffic is sent to the attacker (often for MITM).
8. 254 usable (`.1`–`.254`); broadcast `192.168.1.255`; network `192.168.1.0`.
9. Confidentiality and integrity (plus server authentication). It does **not** guarantee
   the site is trustworthy, stop phishing/malware, or hide the destination IP.
10. Likely a SYN flood (or scan). Check firewall/IDS logs, `ss -s`, connection table,
    and upstream flow logs. First action: rate-limit/SYN cookies or block the source at
    the edge — then confirm it's not a legitimate traffic spike.

---

## Next

Module 2 — Security+: CIA, risk, authentication, crypto, attacks, defenses, and the
MiniSOC threat model.
