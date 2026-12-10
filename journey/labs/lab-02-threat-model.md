# Lab 02 — Build a Tiny Threat Model

**Goal:** Create MiniSOC threat model v1 for a small home-lab system. You will identify
assets, entry points, threats, controls, gaps, and the detections you need.

**Time:** 45–75 minutes  
**Scope:** Your own machine or a lab VM you own. No scanning external systems.

**Deliverable:** `journey/labs/lab02-threat-model.md` (your notes) and a short threat
model table.

---

## Safety check

- [ ] I will model my own system or a lab I own.
- [ ] I will not include real passwords, tokens, private keys, or personal data.
- [ ] I will treat exposed services as findings to fix, not toys to leave open.

---

## Part A — Pick the system

Choose one system to model. Good options:

- your Linux laptop
- a Linux VM used for labs
- your future MiniSOC host

Write:

```text
System name:
Owner:
Purpose:
In scope:
Out of scope:
```

Keep scope small. A one-machine lab is perfect.

---

## Part B — Inventory assets

List what matters. Use the output from Lab 01 if helpful.

```bash
hostname
ip -brief addr
ss -tuln
ls -la ~
```

Fill this table:

| Asset | Why it matters | CIA priority |
|---|---|---|
| User account |  |  |
| SSH service / remote access |  |  |
| System logs (`/var/log`) |  |  |
| Project files (`journey/`, scripts) |  |  |
| Network connectivity |  |  |

Add or remove rows to match your system.

---

## Part C — Entry points

An entry point is any way data, users, or network traffic can interact with the system.

| Entry point | Who can reach it | Notes |
|---|---|---|
| Local login / keyboard |  |  |
| SSH (if enabled) |  |  |
| Web browser / downloads |  |  |
| Package install / updates |  |  |
| USB devices |  |  |

Use `ss -tuln` to confirm which network entry points actually exist.

---

## Part D — Threats and risks

Write at least 5 threats. Be specific.

| ID | Threat | Asset | Vulnerability / weakness | Likelihood | Impact | Risk | Existing control |
|---|---|---|---|---|---|---|---|
| T1 | SSH password guessing | SSH account | Weak password / exposed port |  |  |  |  |
| T2 | Malware from download | User account | Unsafe download / no isolation |  |  |  |  |
| T3 | Device theft | Laptop/files | No disk encryption / weak lock |  |  |  |  |
| T4 | Log tampering | Evidence | Broad permissions / no backups |  |  |  |  |
| T5 | Misconfigured open service | Host | Service left listening |  |  |  |  |

Use Low/Medium/High. The reasoning matters more than the label.

---

## Part E — Controls and gaps

For your top 3 risks, define a control and a gap.

| Risk | Prevent | Detect | Correct | Gap |
|---|---|---|---|---|
| T1 |  |  |  |  |
| T? |  |  |  |  |
| T? |  |  |  |  |

Examples:

- Prevent: disable password SSH auth, use keys, firewall, updates.
- Detect: alert on repeated failed logins.
- Correct: block source, rotate credentials, review logs.

---

## Part F — MiniSOC detections

Pick 3 detections MiniSOC should eventually implement.

| Detection | Data source | What indicates suspicious behavior? | ATT&CK-style behavior |
|---|---|---|---|
| Failed SSH burst | auth logs | Many failures from same source in short window | Credential Access |
| New listening port | `ss` snapshots | Port appears that wasn't in baseline | Persistence / Service |
| Unexpected sudo use | auth logs | sudo by unexpected user/time | Privilege Escalation |

These become inputs to Module 04/05/07/09.

---

## Evidence to save

Create `journey/labs/lab02-threat-model.md` with:

- system scope
- asset table
- entry points
- threat table
- top 3 risks with controls/gaps
- 3 planned detections
- 5-line reflection: what surprised you about your own system?

## Stretch

- Draw the system as a simple diagram (boxes/arrows in text is fine).
- Mark which threats are local-only vs network-reachable.
- Add one availability threat and one integrity threat.
