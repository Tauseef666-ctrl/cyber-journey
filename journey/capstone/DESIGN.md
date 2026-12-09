# Capstone — MiniSOC

> A lightweight security operations center for a home lab: collect logs, normalize
> them, detect attacks, visualize alerts, and write the incident report.

This is the project we build **across the whole course**, one module at a time. It is
the proof that you can do the work, not just talk about it.

---

## 1. Why this project

It combines every module in the 90-day plan:

| Curriculum module | How MiniSOC uses it |
|---|---|
| Networking | Understand flows, ports and protocols; define "normal" |
| Security+ | Threat model, CIA, least privilege, incident response |
| Linux | Log sources, collector, hardening, deployment |
| Python | Parser, detection engine, tests, CLI |
| Traffic analysis | PCAP analysis, scan/brute-force/DNS-tunneling detections |
| Git | Branches, commits, releases, reproducible setup |
| ELK | Ingest → search → dashboard, mapped to Elastic or a lightweight stack |
| Cloud | Deploy the dashboard, IAM and logging basics |
| Hacking | Attack your own lab, validate detections, write the report |
| Career | README, demo, resume bullets, STAR stories |

It is also **safe**: all data is synthetic or from your own isolated lab. We do not
scan the internet, attack third parties, or store real credentials.

---

## 2. The problem

A small home lab produces logs, but nobody reads them:

- Linux auth events are scattered in `/var/log`.
- Firewall logs are noisy and unstructured.
- Packet captures are huge and unreadable by hand.
- There is no baseline, so "suspicious" is a guess.
- When something happens, there is no timeline, no evidence, no report.

**MiniSOC answers three questions:**

1. What happened? (visibility)
2. Was it bad? (detection + context)
3. What do we do about it? (triage + report)

---

## 3. Architecture

```
  SOURCES                    PIPELINE                         OUTPUTS
┌──────────────┐
│ auth.log     │──┐
├──────────────┤  │     ┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│ firewall.log │──┼────▶│ collect.sh   │────▶│ parse_logs.py│────▶│ events.jsonl │
├──────────────┤  │     │ (snapshot +  │     │ (normalize)  │     └──────┬───────┘
│ ss snapshot  │──┤     │  copy logs)  │     └──────────────┘            │
├──────────────┤  │                                                    ▼
│ sample.pcap  │──┘                                          ┌──────────────────┐
└──────────────┘                                             │ detect.py        │
                                                             │ (rules + score)  │
                                                             └────────┬─────────┘
                                                                      │
                                                     ┌────────────────┴──────────────┐
                                                     ▼                               ▼
                                            ┌──────────────────┐          ┌──────────────────┐
                                            │ alerts.jsonl /   │          │ dashboard.html   │
                                            │ SQLite           │          │ (3 views)        │
                                            └────────┬─────────┘          └──────────────────┘
                                                     ▼
                                            ┌──────────────────┐
                                            │ incident-report.md│
                                            └──────────────────┘
```

**Design rule:** each stage reads a file and writes a file. No hidden state. You can
run any stage alone, test it, and explain it. That is what makes it debuggable and
credible.

---

## 4. Data model

Every event becomes one JSON object per line (JSONL), regardless of source:

```json
{
  "ts": "2026-12-03T14:05:11Z",
  "source": "auth",
  "event_type": "login_failed",
  "src_ip": "192.168.1.50",
  "dst_ip": "192.168.1.10",
  "src_port": 51544,
  "dst_port": 22,
  "user": "root",
  "action": "failure",
  "raw": "Dec  3 14:05:11 lab sshd[1234]: Failed password for root from 192.168.1.50 port 51544 ssh2",
  "tags": ["ssh", "authentication"]
}
```

**Why this shape:** it is queryable (`jq`, SQLite, Elasticsearch), extensible (add
fields without breaking consumers), and human-readable.

---

## 5. Detection rules (v1)

Each rule has an ID, a plain-language description, a threshold, a MITRE ATT&CK
technique, and a false-positive story.

| ID | Name | Logic | ATT&CK | Likely false positive |
|---|---|---|---|---|
| R01 | Port scan | ≥15 unique destination ports from one source in 60s | T1046 | Vulnerability scanner (authorized) |
| R02 | SSH brute force | ≥5 failed logins for one user/IP in 5 min | T1110 | User forgot password; misconfigured script |
| R03 | Cleartext login | HTTP POST to `/login` with a password field on port 80 | T1040/T1071 | Legacy internal app |
| R04 | DNS beaconing | ≥10 queries to one domain at regular intervals (low jitter) | T1071.004 | Software update check |
| R05 | Suspicious DNS | Label >50 chars or high entropy, or NXDOMAIN spike | T1568.002 | CDN/analytics domains; typo |
| R06 | ARP anomaly | Same IP observed with two MACs | T1557 | DHCP change, failover, VM migration |
| R07 | Web scan | ≥20 404s from one IP in 60s | T1595 | Broken links, crawler |
| R08 | New listener | A listening port appears that is not in the baseline | T1205 | Legitimate new service; update baseline |

**Tuning principle:** a detection is not "done" when it fires on an attack. It is done
when you can explain why it **doesn't** fire on normal traffic.

---

## 6. Build phases

### Phase 0 — Design (now)
- [ ] Read this document.
- [ ] Threat-model the lab: assets, entry points, adversaries, top 5 risks.
- [ ] Write the rules you want in `docs/DETECTIONS.md`.
- [ ] Decide the data sources you can actually produce.

### Phase 1 — Repo skeleton (Git module)
- [ ] `README.md`, `LICENSE`, `.gitignore`, `Makefile`.
- [ ] Folders: `collector/`, `parser/`, `detector/`, `pcap/`, `dashboard/`, `data/`, `docs/`, `tests/`.
- [ ] Sample data generator (synthetic auth/firewall/DNS logs).
- [ ] First commit + tag `v0.1.0`.

### Phase 2 — Collector (Linux module)
- [ ] `collect.sh`: timestamped snapshot of `ip addr`, `ip route`, `ss -tuln`,
      `who`, `last`, recent auth events, and selected `/var/log` files.
- [ ] Output to `data/raw/<timestamp>/`.
- [ ] Idempotent, `set -euo pipefail`, no secrets, safe paths.

### Phase 3 — Parser (Python module)
- [ ] Read auth/firewall/DNS samples.
- [ ] Normalize to the JSON schema.
- [ ] Handle malformed lines without crashing.
- [ ] Tests for each source format.
- [ ] CLI: `python3 parse_logs.py --input data/raw --output data/events.jsonl`.

### Phase 4 — Detection engine (Python module)
- [ ] Sliding-window rules R01–R08.
- [ ] Severity scoring (low/medium/high/critical).
- [ ] Deduplicate alerts; include evidence (first/last seen, counts, sample raws).
- [ ] CLI: `python3 detect.py --events data/events.jsonl --out data/alerts.jsonl`.
- [ ] Unit tests with synthetic attack and benign data.

### Phase 5 — PCAP analyzer (Traffic module)
- [ ] Parse PCAP headers with `struct` (or `scapy` if available).
- [ ] Summarize flows, top talkers, protocols, ports.
- [ ] Detect scan-like SYN patterns and DNS tunneling indicators.
- [ ] CLI: `python3 pcap_summary.py --pcap sample.pcap`.

### Phase 6 — Dashboard (ELK/web module)
- [ ] Three views: alerts over time, top source IPs, severity breakdown.
- [ ] Table of alerts with evidence and a triage status.
- [ ] Static HTML + Chart.js (no build step), or Kibana if Docker is available.
- [ ] Map each view to its Elasticsearch/Kibana equivalent in `docs/ELK-MAPPING.md`.

### Phase 7 — Deploy (Cloud module)
- [ ] Deploy the dashboard as a static site (GitHub Pages / Cloudflare Pages).
- [ ] Synthetic data only; no internal IPs if you prefer.
- [ ] Write `docs/DEPLOY.md` with IAM/least-privilege notes.
- [ ] Add a live demo link to the README.

### Phase 8 — Attack/defense validation (Hacking module)
- [ ] Simulate 5 attacks **in your own lab only**:
      1. localhost port scan,
      2. synthetic SSH brute force,
      3. cleartext HTTP login against a local test app,
      4. DNS beaconing pattern in a synthetic capture,
      5. ARP anomaly in a synthetic capture.
- [ ] Confirm each detection fires.
- [ ] Measure false positives on a benign baseline.
- [ ] Tune thresholds and document the tradeoff.

### Phase 9 — Report and demo (Career module)
- [ ] `docs/INCIDENT-REPORT.md`: summary, timeline, evidence, impact, root cause,
      containment, eradication, recovery, lessons learned.
- [ ] `docs/RUNBOOK.md`: how to run the pipeline from a clean clone.
- [ ] 2-minute demo script and a 10-minute walkthrough.
- [ ] Resume bullets + 3 STAR stories.

---

## 7. Repository layout (target)

```
minisoc/
├── README.md
├── LICENSE
├── Makefile
├── .gitignore
├── collect.sh
├── parse_logs.py
├── detect.py
├── pcap_summary.py
├── data/
│   ├── raw/            # collected snapshots (gitignored)
│   ├── samples/        # synthetic, safe to commit
│   └── events.jsonl    # generated
├── dashboard/
│   ├── index.html
│   └── app.js
├── docs/
│   ├── THREAT-MODEL.md
│   ├── DETECTIONS.md
│   ├── ELK-MAPPING.md
│   ├── RUNBOOK.md
│   └── INCIDENT-REPORT.md
├── tests/
│   ├── test_parser.py
│   └── test_detector.py
└── rules/
    └── rules.yaml
```

---

## 8. Success criteria

- [ ] `make demo` runs collect → parse → detect → dashboard on sample data.
- [ ] 5/5 simulated attacks detected.
- [ ] ≤5% false-positive rate on a clean baseline (documented, not hand-waved).
- [ ] Every alert contains enough evidence to investigate without re-running.
- [ ] A fresh clone works from the README in under 10 minutes.
- [ ] The dashboard loads with no backend and no secrets.
- [ ] The incident report tells a coherent story with a timeline.
- [ ] You can explain every design choice and one tradeoff for each.

---

## 9. Stretch goals (only after v1 works)

- Suricata rules for the same detections; compare with your Python engine.
- Sigma rules and a converter.
- Elasticsearch/OpenSearch + Kibana dashboard.
- Threat-intel enrichment (AbuseIPDB/VirusTotal — read-only, rate-limited, no keys in Git).
- GeoIP enrichment (local MaxMind database).
- Alert deduplication and suppression windows.
- A simple SOAR playbook: on brute force, block the IP in the local firewall.
- MITRE ATT&CK Navigator layer exported from your rules.

---

## 10. Ethics and safety

- All attacks are against **your own isolated lab** or synthetic data.
- No public scanning, no third-party targets, no real credentials.
- Redact internal IPs/usernames before publishing screenshots if you prefer.
- Never commit secrets, API keys, private keys, or real logs with personal data.
- If you deploy publicly, use synthetic data and a read-only dashboard.
- Document the scope and rules of engagement in `docs/THREAT-MODEL.md`.

---

## 11. What you will be able to say in an interview

> "I built MiniSOC, a Python-based detection pipeline for a home lab. It collects
> Linux and firewall logs, normalizes them to JSONL, runs eight threshold and
> behavioral detections mapped to MITRE ATT&CK, and visualizes alerts in a static
> dashboard. I validated it against five simulated attacks in an isolated lab and
> measured the false-positive rate on a benign baseline. The hardest part was tuning
> the DNS beaconing rule: legitimate update checks looked regular, so I added jitter
> and domain-reputation context. Here's the incident report and the tradeoff log."

That is a 30-second answer that beats "I watched a 40-hour video course."
