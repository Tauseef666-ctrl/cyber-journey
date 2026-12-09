# Progress Tracker

**Start date:** _fill in when you begin_  
**Cadence:** 1–2 focused hours/day  
**Rule:** a day is done when you can **do it** and **explain it**, not when you watched it.

Status legend: `[ ]` not started · `[x]` done · `[~]` in progress · `[!]` needs review

---

## Phase 1 — Networking (Days 1–7)

- [ ] **Day 1** — Network models: OSI vs TCP/IP, encapsulation, host/switch/router
- [ ] **Day 2** — Addressing: MAC, IPv4/IPv6, ports, private ranges, NAT, CIDR
- [ ] **Day 3** — TCP vs UDP, 3-way handshake, flags, common protocols
- [ ] **Day 4** — DNS, DHCP, ARP: how names, addresses and MACs are resolved
- [ ] **Day 5** — HTTP/HTTPS/TLS: read a request and certificate
- [ ] **Day 6** — Devices, topologies, wireless, firewalls, IDS/IPS
- [ ] **Day 7** — Review + Lab 01 + network baseline + quiz

**Checkpoint:** Explain `https://example.com` from DNS to render, with one attack at each layer.

---

## Phase 2 — Security+ (Days 8–14)

- [ ] **Day 8** — CIA triad, risk, threats, vulnerabilities, assets
- [ ] **Day 9** — Authentication, authorization, MFA, IAM, least privilege
- [ ] **Day 10** — Cryptography: symmetric, asymmetric, hashing, PKI, TLS
- [ ] **Day 11** — Malware, social engineering, phishing, human factor
- [ ] **Day 12** — Network attacks: sniffing, spoofing, MITM, DoS, DNS attacks
- [ ] **Day 13** — Defenses: firewalls, IDS/IPS, segmentation, hardening, backups
- [ ] **Day 14** — Incident response lifecycle + MiniSOC threat model

**Checkpoint:** Threat model MiniSOC with 5 risks and 5 controls.

---

## Phase 3 — Linux (Days 15–28)

- [ ] **Day 15** — Filesystem hierarchy, shell, navigation, help
- [ ] **Day 16** — Users, groups, permissions, `sudo`, special bits
- [ ] **Day 17** — Processes, signals, `systemd`, services, logs
- [ ] **Day 18** — Package management, updates, repositories
- [ ] **Day 19** — Text processing: `grep`, `sed`, `awk`, `cut`, `sort`, `uniq`
- [ ] **Day 20** — Pipes, redirection, `find`, `xargs`
- [ ] **Day 21** — Bash scripting: variables, conditionals, loops, functions
- [ ] **Day 22** — Logs: `/var/log`, `journalctl`, syslog, auth events
- [ ] **Day 23** — Networking on Linux: `ip`, `ss`, `dig`, `curl`, `openssl`
- [ ] **Day 24** — Storage, mounts, cron/timers, environment
- [ ] **Day 25** — Hardening: SSH, users, `sudo`, firewall, updates
- [ ] **Day 26** — Monitoring: `top`, `ps`, `lsof`, `auditd`, baselines
- [ ] **Day 27** — Build `collect.sh` log/asset collector
- [ ] **Day 28** — Review + Linux quiz + collector test

**Checkpoint:** On a suspicious host, find process + log + connection in 10 minutes.

---

## Phase 4 — Python (Days 29–42)

- [ ] **Day 29** — Setup, syntax, types, variables, input/output
- [ ] **Day 30** — Conditionals, loops, `range`, `enumerate`, `zip`
- [ ] **Day 31** — Functions, arguments, modules, `venv`
- [ ] **Day 32** — Strings, lists, tuples, dicts, sets, comprehensions
- [ ] **Day 33** — Files, paths (`pathlib`), JSON, CSV
- [ ] **Day 34** — Exceptions, logging, `argparse`, exit codes
- [ ] **Day 35** — Regex: parse log lines and extract fields
- [ ] **Day 36** — Classes, dataclasses, type hints
- [ ] **Day 37** — Security stdlib: `os`, `subprocess`, `socket`, `ipaddress`, `hashlib`
- [ ] **Day 38** — HTTP with `urllib`, APIs, JSON, rate limits
- [ ] **Day 39** — Testing with `unittest` (and `pytest` if available)
- [ ] **Day 40** — Project layout, packaging, README, Makefile
- [ ] **Day 41** — Build `parse_logs.py` (auth log → normalized JSONL)
- [ ] **Day 42** — Build `detect.py` v1 (threshold rules) + tests

**Checkpoint:** A tested 100-line tool with `--help`, validation and JSON output.

---

## Phase 5 — Traffic Analysis (Days 43–56)

- [ ] **Day 43** — Capture mechanics, promiscuous mode, PCAP format
- [ ] **Day 44** — Wireshark UI, display filters, coloring, profiles
- [ ] **Day 45** — Wireshark deep dive: TCP streams, TLS, DNS, HTTP
- [ ] **Day 46** — `tcpdump` essentials and BPF filters
- [ ] **Day 47** — `tshark` field extraction for automation
- [ ] **Day 48** — Protocol analysis: ARP, DHCP, DNS, HTTP, TCP
- [ ] **Day 49** — Attack patterns: scans, brute force, beaconing, tunneling
- [ ] **Day 50** — IDS/IPS: signatures vs anomalies, placement, tuning
- [ ] **Day 51** — Suricata install, config, rule sources
- [ ] **Day 52** — Write 3 Suricata rules (scan, cleartext login, DNS)
- [ ] **Day 53** — Parse PCAP with Python (`struct`/`scapy`)
- [ ] **Day 54** — Build `pcap_summary.py` (flows, top talkers, protocols)
- [ ] **Day 55** — Detect scan + DNS tunneling in a sample capture
- [ ] **Day 56** — Review + traffic quiz + detection write-up

**Checkpoint:** Produce a timeline and one defensible conclusion from a capture.

---

## Phase 6 — Git (Days 57–63)

- [ ] **Day 57** — Git model, `init`, `add`, `commit`, `status`, `diff`
- [ ] **Day 58** — History, `log`, `show`, restore, revert, reset
- [ ] **Day 59** — Branches, merge, conflicts
- [ ] **Day 60** — Remotes, `push`/`pull`, pull requests, review
- [ ] **Day 61** — Tags, releases, `.gitignore`, license
- [ ] **Day 62** — Workflow: feature branches, conventional commits, secrets hygiene
- [ ] **Day 63** — MiniSOC repo setup + tag `v0.1.0`

**Checkpoint:** Recover a deleted file and explain a merge conflict.

---

## Phase 7 — ELK (Days 64–70)

- [ ] **Day 64** — Elastic Stack architecture, use cases, alternatives
- [ ] **Day 65** — Elasticsearch: indices, documents, mappings, queries
- [ ] **Day 66** — Logstash/Beats: ingest, parse, enrich
- [ ] **Day 67** — Kibana: Discover, visualizations, dashboards
- [ ] **Day 68** — ECS fields, pipelines, structured logging
- [ ] **Day 69** — Detection rules, alerts, timelines, triage
- [ ] **Day 70** — Build 3 dashboard panels (or SQLite/static equivalent)

**Checkpoint:** Explain index/document/mapping and build one panel from raw logs.

---

## Phase 8 — Cloud (Days 71–77)

- [ ] **Day 71** — Cloud models, shared responsibility, regions/AZs
- [ ] **Day 72** — IAM: users, roles, policies, least privilege, MFA
- [ ] **Day 73** — Network security: VPC, subnets, security groups, NACLs
- [ ] **Day 74** — Logging/monitoring: CloudTrail, CloudWatch, GuardDuty
- [ ] **Day 75** — Compute/storage security, secrets, patching
- [ ] **Day 76** — Deploy static MiniSOC dashboard (synthetic data only)
- [ ] **Day 77** — Cloud security checklist + review

**Checkpoint:** Draw the shared-responsibility line and list 3 exposure risks.

---

## Phase 9 — Review + Practice (Days 78–84)

- [ ] **Day 78** — Review weak areas; flashcards; redo quizzes
- [ ] **Day 79** — Home lab: VM, isolated network, snapshots
- [ ] **Day 80** — TryHackMe beginner path (legal, guided)
- [ ] **Day 81** — TryHackMe/HTB room: recon + enumeration notes
- [ ] **Day 82** — Safe simulations in own lab (scan, brute force, DNS)
- [ ] **Day 83** — Validate detections, tune thresholds, document FPs
- [ ] **Day 84** — Capstone integration test: collect → detect → dashboard

**Checkpoint:** End-to-end pipeline runs on fresh sample data.

---

## Phase 10 — Hacking (Days 85–90)

- [ ] **Day 85** — Rules of engagement, scope, recon/OSINT
- [ ] **Day 86** — Scanning and enumeration (authorized lab only)
- [ ] **Day 87** — Web vulnerabilities: OWASP Top 10
- [ ] **Day 88** — Exploitation concepts in a lab; evidence collection
- [ ] **Day 89** — Privilege escalation basics; detection mapping
- [ ] **Day 90** — Final demo + incident report + lessons learned

**Checkpoint:** 5/5 simulated attacks detected; report explains impact and fixes.

---

## Career (Days 91–95)

- [ ] **Day 91** — One-page resume (`cv.md`) using labs/CTFs/projects
- [ ] **Day 92** — Portfolio README + 2-minute demo script
- [ ] **Day 93** — Job search: 10 postings, `career-ops` setup
- [ ] **Day 94** — Score postings; tailor CVs for ≥4/5 fits
- [ ] **Day 95** — Apply + STAR stories + interview prep

---

## Capstone milestones

| Milestone | Artifact | Status |
|---|---|---|
| M0 | Design + threat model approved | [ ] |
| M1 | Repo skeleton + sample data + README | [ ] |
| M2 | Linux collector (`collect.sh`) | [ ] |
| M3 | Log parser (`parse_logs.py`) | [ ] |
| M4 | Detection engine (`detect.py`) + tests | [ ] |
| M5 | PCAP analyzer (`pcap_summary.py`) | [ ] |
| M6 | Dashboard + 3 views | [ ] |
| M7 | Deployed demo link | [ ] |
| M8 | Attack/defense validation + tuning | [ ] |
| M9 | Incident report + final demo | [ ] |

---

## Reflection log

After each module, answer these in 3–5 lines:

1. What can I now do that I couldn't before?
2. What surprised me?
3. What is still fuzzy?
4. What did I build, and where is it?

### Template

```
## Day __ — <topic>
- Did:
- Learned:
- Fuzzy:
- Artifact / link:
```

---

## Quiz scores

| Lesson | Score | Date | Notes |
|---|---|---|---|
| 01 Networking | /10 | | |
| 02 Security | /10 | | |
| 03 Linux | /10 | | |
| 04 Python | /10 | | |
| 05 Traffic | /10 | | |
| 06 Git | /10 | | |
| 07 ELK | /10 | | |
| 08 Cloud | /10 | | |
| 09 Hacking | /10 | | |
