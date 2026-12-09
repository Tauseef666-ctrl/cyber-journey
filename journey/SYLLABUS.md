# The 10-Module Syllabus

This is the upstream 90-day roadmap, translated into **what you will actually be able
to do**. Days are a guide, not a deadline. Each module ends with a checkpoint; the
capstone grows with you.

| # | Module | Days | Core question | Capstone artifact |
|---|---|---|---|---|
| 0 | Orientation | today | How does this course work? | Workspace + baseline |
| 1 | Networking (Network+) | 1–7 | How does a packet get from A to B? | Network baseline |
| 2 | Security (Security+) | 8–14 | What are we protecting, from whom? | Threat model |
| 3 | Linux | 15–28 | How do I operate and defend a Linux host? | Log collector |
| 4 | Python | 29–42 | How do I automate analysis? | Parser + detection engine |
| 5 | Traffic analysis | 43–56 | What is actually on the wire? | PCAP analyzer + rules |
| 6 | Git | 57–63 | How do I ship work reproducibly? | Clean repo + releases |
| 7 | ELK | 64–70 | How do I search and visualize logs? | Dashboard |
| 8 | Cloud | 71–77 | How do I run this securely online? | Deployed dashboard |
| 9 | Review + hacking | 78–90 | Can I break it and catch myself? | Attack/defense report |
| 10 | Career | 91–95 | How do I prove it to an employer? | Resume + portfolio |

---

## Module 1 — Networking (Days 1–7)

**Goal:** Read a network conversation the way you read a sentence.

**Concepts:** OSI and TCP/IP models; encapsulation; MAC vs IP vs port; IPv4/IPv6;
subnets, CIDR, default gateway, NAT; TCP vs UDP; handshake; DNS, DHCP, ARP, ICMP;
HTTP/HTTPS/TLS; switches, routers, firewalls; wireless basics; common attacks
(sniffing, spoofing, MITM, DoS, scanning, DNS poisoning, rogue AP).

**Key questions:** What are the 5 tuples? What happens when I type a URL? What is
"normal" for my network? Which layer does each attack target?

**Lab:** Inspect your interfaces, routes, listeners, DNS and a live TLS connection.
Build a baseline note.

**Capstone link:** You cannot detect evil traffic if you don't know normal traffic.

**Checkpoint:** Explain a browser request from DNS to rendered page, and name one
security failure at each layer.

---

## Module 2 — Security+ (Days 8–14)

**Goal:** Think in assets, threats, vulnerabilities, likelihood and impact.

**Concepts:** CIA triad; risk = likelihood × impact; authentication vs authorization;
MFA; least privilege; cryptography (symmetric, asymmetric, hashing, PKI, TLS);
malware types; social engineering and phishing; network attacks; defense in depth;
firewalls, IDS/IPS, segmentation, hardening; incident response lifecycle; backups and
business continuity; basic forensics and chain of custody.

**Key questions:** What am I protecting? Who would attack it and why? What is the
cheapest control with the biggest risk reduction? What do I do in the first hour of an
incident?

**Lab:** Threat-model MiniSOC: assets, entry points, adversaries, top 5 risks, controls.

**Capstone link:** The threat model decides which detections are worth building.

**Checkpoint:** Explain the CIA triad with one real example each, and walk through an
incident from detection to lessons learned.

---

## Module 3 — Linux (Days 15–28)

**Goal:** Be dangerous on the command line and comfortable reading logs.

**Concepts:** Filesystem hierarchy; navigation; users, groups, permissions, `sudo`;
processes, signals, `systemd`; package management; `grep`, `sed`, `awk`, `cut`, `sort`,
`uniq`, `find`, `xargs`; pipes and redirection; Bash scripting (variables, conditionals,
loops, functions, arguments, `set -euo pipefail`); logs (`/var/log`, `journalctl`,
syslog); networking (`ip`, `ss`, `dig`, `curl`); cron/timers; SSH hardening; firewalls;
monitoring (`top`, `ps`, `lsof`); basic auditing.

**Key questions:** Where do login events come from? Who is listening on this port? What
changed since yesterday? How would I collect evidence without altering it?

**Lab:** Build `collect.sh` that snapshots interfaces, routes, listeners, logged-in
users and recent auth events into timestamped files.

**Capstone link:** The collector is the capstone's eyes and ears.

**Checkpoint:** Given a suspicious Linux box, find the process, the log evidence and
the network connection in under 10 minutes.

---

## Module 4 — Python (Days 29–42)

**Goal:** Automate the boring parts of security analysis.

**Concepts:** Syntax, types, control flow; functions and modules; lists, dicts, sets,
comprehensions; files and paths; JSON/CSV; exceptions and logging; `argparse`; regex;
classes/dataclasses; standard library for security (`os`, `subprocess`, `socket`,
`ipaddress`, `hashlib`, `ssl`, `sqlite3`, `urllib`); virtual environments; testing;
project layout; readable code.

**Key questions:** What is the smallest useful script? How do I test it without real
attacks? How do I fail safely?

**Lab:** Parse `auth.log`-style lines, extract failed logins, count by IP/user, output
JSON. Then add tests.

**Capstone link:** The parser and detection engine are Python.

**Checkpoint:** Write a 100-line tool with `--help`, input validation, tests and
structured output — without copy-pasting from a tutorial.

---

## Module 5 — Traffic Analysis (Days 43–56)

**Goal:** Turn packets into evidence.

**Concepts:** Capture mechanics (promiscuous mode, SPAN/TAP); PCAP format; Wireshark
display filters; following TCP streams; TLS metadata without decryption; `tcpdump`
filters; `tshark` fields; protocol analysis (TCP, UDP, DNS, HTTP, ARP, DHCP, ICMP);
attack patterns (port scans, brute force, beaconing, DNS tunneling, cleartext creds);
IDS/IPS concepts; signatures vs anomalies; Suricata rules; parsing PCAPs with Python.

**Key questions:** What is the conversation? Who started it? Is this volume, timing or
content abnormal? What would the log look like if this were benign?

**Lab:** Analyze a public sample PCAP; answer 10 questions; write 3 detection rules.

**Capstone link:** The PCAP analyzer and traffic detections.

**Checkpoint:** Given a capture, produce a timeline and one defensible conclusion.

---

## Module 6 — Git (Days 57–63)

**Goal:** Make your work reproducible, reviewable and easy to collaborate on.

**Concepts:** Snapshots vs commits; staging; diffs; history; branches; merges and
conflicts; remotes; pull requests; tags/releases; `.gitignore`; secrets hygiene;
conventional commits; a simple feature-branch workflow.

**Key questions:** What changed, why, and who reviewed it? Can someone reproduce this
from a clean clone?

**Lab:** Initialize the MiniSOC repo, add a README/license, make a feature branch, open
a PR against your own repo, tag `v0.1.0`.

**Capstone link:** Every phase lands as a commit with a clear message.

**Checkpoint:** Recover a deleted file from history and explain what a merge conflict is.

---

## Module 7 — ELK (Days 64–70)

**Goal:** Search, correlate and visualize logs at scale.

**Concepts:** Elastic Stack architecture (Elasticsearch, Logstash, Kibana, Beats);
indices, documents, mappings, queries; ingest pipelines; ECS fields; dashboards;
detection rules and alerts; timelines. If Docker is unavailable, we build the same
pipeline with SQLite + a static dashboard and map each concept to Elastic.

**Key questions:** What questions will I ask of this data? Which fields must be
structured? What does a useful alert look like at 3 a.m.?

**Lab:** Ingest MiniSOC JSONL into Elastic (or SQLite), build three visualizations:
failed logins over time, top source IPs, alert severity breakdown.

**Capstone link:** The dashboard and alert triage view.

**Checkpoint:** Explain index vs document vs mapping, and build one dashboard panel
from raw logs.

---

## Module 8 — Cloud (Days 71–77)

**Goal:** Run a small service online without creating a security incident.

**Concepts:** IaaS/PaaS/SaaS; shared responsibility; regions/AZs; IAM users, roles,
policies, least privilege; VPC, subnets, security groups, NACLs; logging (CloudTrail,
CloudWatch, Azure Monitor, GCP Cloud Logging); storage and compute hardening; secrets
management; static site deployment; cost controls.

**Key questions:** Who can access this? What is public by accident? What gets logged?
How do I recover if the account is compromised?

**Lab:** Deploy the MiniSOC dashboard as a static site (GitHub Pages/Cloudflare Pages)
with synthetic data only; write an IAM least-privilege checklist.

**Capstone link:** A live demo link you can put on your resume.

**Checkpoint:** Draw the shared-responsibility line for your deployment and list three
ways it could be exposed.

---

## Module 9 — Review + Hacking (Days 78–90)

**Goal:** Validate your defenses with authorized, ethical attacks.

**Concepts:** Rules of engagement and scope; recon/OSINT; scanning and enumeration;
service analysis; OWASP Top 10; exploitation concepts; privilege escalation basics;
password attacks; lateral movement concepts; evidence collection; detection
engineering; MITRE ATT&CK mapping; reporting. Practice only on TryHackMe, Hack The Box,
VulnHub or your own isolated VMs.

**Key questions:** What would this attack look like in my logs? Did my detection fire?
What is the false-positive rate? How do I explain impact to a non-technical manager?

**Lab:** Run 5 safe simulations against your own lab (localhost port scan, synthetic
SSH brute force, HTTP cleartext login, DNS beaconing, ARP anomaly). Confirm each
detection, tune thresholds, write an incident report.

**Capstone link:** The attack/defense validation and final report.

**Checkpoint:** Detect 5/5 simulated attacks with a defensible false-positive story.

---

## Module 10 — Career (Days 91–95)

**Goal:** Convert the work into interviews.

**Concepts:** One-page resume; ATS-friendly formatting; STAR stories; portfolio README;
demo video; GitHub hygiene; job search; `career-ops` for scoring postings and tailoring
CVs (with privacy cautions); interview questions for SOC/security analyst roles.

**Key questions:** What can I show? What impact did it have? Can I explain the tradeoffs?

**Lab:** Write `cv.md`, three STAR stories, a 2-minute demo script, and apply to 10
roles that score ≥4/5 fit.

**Capstone link:** The project becomes the centerpiece of the resume and interview.

**Checkpoint:** Deliver a 10-minute demo without reading slides, and answer "what would
you do differently?" honestly.
