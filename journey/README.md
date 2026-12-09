# Your Cybersecurity Journey

> The upstream repo is the map. This folder is the trip.

The cloned `90DaysOfCyberSecurity` repo is a **curriculum**, not a program. It links to
videos, courses and labs. This folder turns that link list into a personal course:
lessons in plain language, hands-on labs that run on **this** machine, quizzes, and one
capstone project that combines every module.

## How each lesson works

1. **Read** the lesson file (~15–20 min). Don't highlight — read for the mental model.
2. **Do** the lab (~30–60 min). Type every command. Predict before you press Enter.
3. **Recall** the quiz without notes. Guessing is fine; checking after is the point.
4. **Explain** the lesson in 5 lines, in your own words, in `PROGRESS.md`.
5. **Log** the day and move on. Spaced repetition beats cramming.

A day is "done" when you can **do the thing and explain why it works** — not when you
finish a video.

## The study loop

- 25 minutes focused, 5 minutes break. After 4 rounds, take 20–30 minutes.
- If you're stuck for 20 minutes, ask me. Paste the exact command, the exact output, and
  what you expected instead.
- Review previous lessons on days 1, 3, 7 and 21 after learning them.
- Keep a "questions" list. Confusion is data, not failure.

## Rules of engagement (non-negotiable)

- Only test systems **you own** or have **written permission** to test.
- This machine and an isolated home lab are fair game. Public IPs, school networks,
  employers and "some website I found" are not.
- Never paste real passwords, API keys, private keys or personal data into notes,
  screenshots, Git commits or AI chats.
- We learn how attacks work **to defend against them**. We do not build tools to harm
  people, bypass consent, or hide activity.
- If a command needs `sudo`, read it fully before running it. Never share your password.
- When in doubt: stop and ask. "I wasn't sure" is always an acceptable answer.

## Your environment (checked)

| Item | Status |
|---|---|
| OS | CachyOS (Arch-based), Linux 7.3 |
| Python | 3.14.10 |
| Git | 2.56.1 |
| Network tools | `ip`, `ss`, `ping`, `dig`, `curl`, `openssl` |
| Not installed yet | `pip`, `docker`, `tcpdump`, `tshark`, `nmap`, `nc` |
| `sudo` | requires your password (I won't ask for it) |

We will use the Python standard library and built-in tools first. We'll install
Wireshark/tcpdump/Docker only when a module needs them, and I'll give you the exact
commands. If an install fails, we adapt — the concepts matter more than the tool.

## Folder map

```
journey/
├── README.md              ← you are here
├── SYLLABUS.md            ← the whole 10-module path, what/why/artifact
├── PROGRESS.md            ← 90-day checklist and reflection log
├── lessons/
│   └── 01-network-foundations.md
├── labs/
│   ├── lab-01-network-basics.md
│   └── lab01_probe.py
└── capstone/
    └── DESIGN.md          ← MiniSOC: the project we build across the course
```

## The capstone: MiniSOC

One project, built incrementally, that proves you can do the job:

> **MiniSOC** — a lightweight security operations center for a home lab. It collects
> logs, normalizes them, detects attacks, visualizes alerts, and produces an incident
> report.

Every module contributes one piece:

| Module | Contribution |
|---|---|
| Networking | Understand the traffic you collect; baseline "normal" |
| Security+ | Threat model, CIA triad, incident response structure |
| Linux | Log sources, collector script, hardening, deployment |
| Python | Parser, detection engine, tests |
| Traffic analysis | PCAP analysis, scan/brute-force/DNS-tunneling detections |
| Git | Clean history, branches, releases |
| ELK | Ingest → search → dashboard mental model (Elastic or lightweight alternative) |
| Cloud | Deploy the dashboard, IAM and logging basics |
| Hacking | Attack your own lab, validate detections, write the report |
| Career | README, demo, resume bullets, interview stories |

Read `capstone/DESIGN.md` now — not to build it yet, just to see where we're going.
Then start `lessons/01-network-foundations.md`.

## What "done" looks like

By the end you will have:

- A working MiniSOC repo with a Python detection engine and dashboard
- 5+ documented detections mapped to MITRE ATT&CK
- A packet-analysis lab and an incident report
- A Linux log collector and hardening checklist
- A public, reproducible project you can explain for 10 minutes without notes
- Resume bullets and STAR stories backed by real work

That is worth more than a certificate you watched videos for.
