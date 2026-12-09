# Lab 01 — Map Your Own Network

**Goal:** Turn the lesson into observations. You will inspect your interfaces, routes,
listening ports, DNS resolution, and a real HTTPS/TLS connection, then write a baseline.

**Time:** 45–60 minutes  
**Scope:** **This machine only.** No scanning other hosts, no public IPs, no aggressive
traffic. Every command below is read-only or makes one normal HTTPS request.

**Deliverable:** `journey/labs/lab01-notes.md` with the template at the bottom filled in.

---

## Safety check

- [ ] I will only inspect my own machine.
- [ ] I will not run a port scanner against any host I do not own.
- [ ] I will not paste passwords, tokens, or personal data into my notes.
- [ ] If a command asks for `sudo`, I will read it before running it.

---

## Part A — Who am I on the network?

Run:

```bash
ip -brief addr
ip route
ip neigh
```

Answer:

1. Which interface is your main connection (`wlan0`, `eth0`, `enp…`)? Is it up?
2. What is your IPv4 address and prefix (e.g. `192.168.1.23/24`)?
3. What is your MAC address? Does it match the "link/ether" value?
4. What is your default gateway? Which interface does it use?
5. What is in your ARP cache? Pick one entry and explain what it means.

> If `ip neigh` is empty, `ping -c 2 <your-gateway>` and check again. If ICMP is blocked,
> that itself is a useful observation.

---

## Part B — Who is listening?

```bash
ss -tuln
ss -tulpn        # may show process names only for your own processes
```

Read the columns: `Netid` (tcp/udp), `State` (LISTEN), `Local Address:Port`,
`Peer Address:Port`, `Process`.

Answer:

1. List every listening port. Which service owns it (SSH, DNS stub, mDNS, etc.)?
2. Which listeners are bound to `127.0.0.1` or `::1`? What does that mean?
3. Which are bound to `0.0.0.0` or `::`? What does **that** mean?
4. Pick one service and ask: does it need to be reachable from the network? If not,
   what would you change?

**Why this matters:** every listening socket is attack surface. A host with 30 open
ports has a much larger conversation surface than one with 3.

---

## Part C — DNS: names to addresses

```bash
dig example.com A +short
dig example.com AAAA +short
dig example.com MX +short
dig example.com TXT +short
```

Then ask a specific resolver (Cloudflare):

```bash
dig @1.1.1.1 example.com A +short
```

And look at the full answer, including TTL:

```bash
dig example.com A
```

Answer:

1. What IP(s) does `example.com` resolve to? Did AAAA return anything?
2. What is the TTL? What does TTL control?
3. Which resolver does your system use by default? (`cat /etc/resolv.conf` or
   `resolvectl status` if available)
4. Did `@1.1.1.1` return the same answer? Why might it differ?
5. In one sentence: what would an attacker gain by controlling this answer?

---

## Part D — Watch a real HTTPS connection

```bash
curl -v --max-time 10 https://example.com -o /dev/null
```

`-v` writes the conversation to stderr; `-o /dev/null` discards the body. Read the
output **slowly**. You should see, in order:

1. `Trying <resolved IP>:443...` — DNS already resolved, TCP connect starting.
2. `Connected to example.com` — TCP handshake done.
3. `ALPN: offers h2,http/1.1` — protocol negotiation.
4. `SSL connection using TLSv1.3 / …` — TLS established.
5. `> GET / HTTP/1.1` and headers — the HTTP request.
6. `< HTTP/1.1 200 OK` and response headers — the reply.

Now inspect the certificate separately:

```bash
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates
```

Answer:

1. Which TLS version and cipher did `curl` negotiate?
2. Who issued the certificate? What is the subject? When does it expire?
3. What does the certificate prove? What does it **not** prove?
4. Find the `Host:` header. Why is it needed when the IP already identifies the server?
5. What would change if you used `http://` instead of `https://`? (Don't actually send
   credentials anywhere; just reason.)

---

## Part E — Read a connection with Python

The script lives in `journey/labs/`. From the repo root, run it against the same host:

```bash
python3 journey/labs/lab01_probe.py example.com
```

Or `cd journey/labs` first and run `python3 lab01_probe.py example.com`.

It resolves the name, times a TCP connect, inspects the TLS certificate, sends a
`HEAD` request, and prints what it learned. No third-party libraries.

Then read the code. Find:

1. Where DNS resolution happens.
2. Where the TCP connection is created.
3. Where TLS wraps the socket.
4. Where the HTTP request is written.
5. Why `server_hostname=` is required for SNI.

---

## Part F — Baseline note

Create `journey/labs/lab01-notes.md` and fill this in with your own observations:

```markdown
# Lab 01 — Network Baseline

Date:
Host / OS:
Network (home / lab / other):

## Interfaces and routes
- Main interface:
- IPv4 / prefix:
- MAC:
- Default gateway:
- DNS resolver:

## Listening services
| Port | Proto | Bound to | Service | Needed? | Notes |
|---|---|---|---|---|---|
| | | | | | |

## DNS
- example.com A:
- TTL:
- Resolver:
- Surprise:

## TLS
- TLS version / cipher:
- Certificate subject:
- Issuer:
- Expiry:
- What it proves / doesn't:

## Connection walkthrough (my words)
1.
2.
3.
4.
5.

## What surprised me
-

## Questions for my instructor
-
```

---

## Stretch (optional, safe)

1. Run `curl -v` against a site you own or a known public site and annotate every line
   with the layer it belongs to (DNS/L3/L4/TLS/HTTP).
2. Compare `curl` timing with `curl -w`:

   ```bash
   curl -sS -o /dev/null -w 'dns=%{time_namelookup}s connect=%{time_connect}s tls=%{time_appconnect}s total=%{time_total}s\n' https://example.com
   ```

   Which phase dominates? What would make it slow?
3. Draw your home network: router, this machine, phone, any IoT device. Mark trust
   boundaries and which devices you actually trust.

---

## Cleanup

Nothing to uninstall. Close the terminal. Keep the notes — they are the first artifact
of your capstone baseline.

---

## Grading yourself

- [ ] I can name my interface, IP/prefix, MAC and gateway without looking.
- [ ] I can explain the difference between `127.0.0.1:port` and `0.0.0.0:port`.
- [ ] I can explain what DNS did before `curl` connected.
- [ ] I can point to the TCP, TLS and HTTP phases in `curl -v` output.
- [ ] I can explain what the certificate proves — and what it doesn't.
- [ ] I wrote a baseline note with at least one "I didn't know that" observation.

If you checked 5/6, you're ready for Module 2. If not, reread the matching lesson
section and rerun the command — that's normal.
