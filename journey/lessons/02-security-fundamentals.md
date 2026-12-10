# Lesson 02 — Security Fundamentals: Think Like a Defender

> Security is not a pile of tools. It is a way of deciding what matters, what can go
> wrong, and what you will do before it does.

**Time:** 60–90 minutes including the lab  
**Prerequisite:** Module 01 (Networking)  
**You will be able to:** explain CIA and AAA, tell the difference between a threat,
vulnerability and risk, choose controls for a simple system, and draft a small threat
model for your MiniSOC lab.

---

## 1. The security question

Module 01 gave you the map: addresses, ports, DNS, TCP, TLS. Security starts when you
ask a harder question:

**What can go wrong with this system, and how would I notice?**

That question has four parts:

| Part | Question | Example |
|---|---|---|
| Asset | What am I protecting? | My laptop, SSH service, logs, credentials |
| Threat | Who/what could cause harm? | Opportunistic scanner, malware, stolen password |
| Vulnerability | What weakness could be used? | Weak password, exposed port, unpatched service |
| Impact | What happens if it succeeds? | Data loss, account takeover, downtime |

A defender does not try to protect "everything from everything." They protect the right
things from the most likely and most damaging failures.

---

## 2. CIA triad: what "secure" means

The CIA triad is the baseline language of security.

| Property | Meaning | Failure example | Common control |
|---|---|---|---|
| **Confidentiality** | Only authorized people/systems can read data | Password database leaked | Encryption, access control, MFA |
| **Integrity** | Data and systems are not altered improperly | Log file tampered with | Hashing, signatures, permissions, version control |
| **Availability** | Systems/data are accessible when needed | Website knocked offline | Backups, redundancy, rate limiting, patching |

Every control improves some part of CIA, and sometimes hurts another.

- Encrypting a laptop improves confidentiality, but a lost key can hurt availability.
- A strict firewall improves confidentiality/integrity, but bad rules can break availability.
- Backups improve availability, but poorly protected backups can leak confidentiality.

**Defender habit:** when you hear a security control, ask "which part of CIA does this
protect, and what does it cost?"

---

## 3. AAA: who gets in

AAA explains access decisions.

| Term | Question | Example |
|---|---|---|
| **Authentication** | Who are you? | Password, SSH key, MFA |
| **Authorization** | What are you allowed to do? | User can read logs but not delete them |
| **Accounting** | What did you do? | Auth logs show login time, source IP, result |

AAA maps directly to MiniSOC:

- **Authentication evidence:** SSH login success/failure in `auth.log`.
- **Authorization evidence:** sudo attempts, permission denied errors.
- **Accounting evidence:** timestamped logs, command history, audit records.

If you do not have accounting, you cannot investigate. If you do not have
authentication, you cannot trust identity. If you do not have authorization, every
authenticated user is effectively an admin.

---

## 4. Threats, vulnerabilities, risk

These words get mixed up. Keep them separate.

- **Threat** — a potential cause of harm. *A port scanner on the internet.*
- **Vulnerability** — a weakness that can be exploited. *SSH allows password auth with a weak password.*
- **Risk** — the chance and impact of a threat exploiting a vulnerability. *Internet-exposed weak SSH is high risk.*

A useful mental formula:

```text
Risk = Likelihood x Impact
```

You do not need fake math. You need honest comparison.

| Scenario | Likelihood | Impact | Risk | Why |
|---|---|---|---|---|
| Internet SSH with password `password123` | High | High | Critical | Automated attacks will find it |
| SSH on localhost only, key auth | Low | Medium | Low | Local-only exposure reduces likelihood |
| Laptop stolen, disk not encrypted | Medium | High | High | Physical loss is common, data exposure is serious |
| Unused service listening on LAN | Medium | Medium | Medium | Smaller exposure, still reachable |

**Defender habit:** reduce likelihood, reduce impact, or both.

- Likelihood controls: patching, firewall, MFA, removing exposed services.
- Impact controls: backups, least privilege, segmentation, encryption.

---

## 5. Common threat categories

You do not need to memorize every attack name. Learn the categories.

| Category | What it looks like | First defense |
|---|---|---|
| **Social engineering / phishing** | Trick a human into clicking, running, or revealing | Verification, MFA, user awareness |
| **Malware** | Malicious code runs on a system | Least privilege, patching, EDR/AV, backups |
| **Credential attacks** | Guessing, stuffing, spraying, stealing passwords | MFA, strong unique passwords, rate limits |
| **Web attacks** | SQLi, XSS, auth flaws against apps | Input validation, WAF, secure coding, logs |
| **Network attacks** | Scanning, spoofing, interception, DoS | Segmentation, TLS, firewall, monitoring |
| **Privilege escalation** | Low-access user becomes admin/root | Least privilege, patching, audit |
| **Data exfiltration** | Data leaves where it should not | Access control, DLP, egress monitoring |

Map category to layer:

- Phishing is often human/application layer.
- Port scan is network/transport.
- ARP spoofing is local network/data link.
- Ransomware is endpoint + business impact.

The same incident often crosses layers.

---

## 6. Controls: administrative, technical, physical

Controls are how you reduce risk.

| Type | Examples |
|---|---|
| **Administrative** | Policies, onboarding/offboarding, training, incident plan |
| **Technical** | Firewall, MFA, encryption, logging, EDR, backups |
| **Physical** | Locks, badges, cameras, secure laptop storage |

Controls also have timing:

| Timing | Purpose | Example |
|---|---|---|
| **Preventive** | Stop it before it happens | MFA, firewall rule, patching |
| **Detective** | Notice when it happens | SIEM alert, auth log review, IDS |
| **Corrective** | Recover after it happens | Restore backup, revoke token, isolate host |

MiniSOC is mostly a **detective** project. But every detection should suggest a
**preventive** or **corrective** action.

---

## 7. Defense in depth

No single control is enough. Assume one fails.

```text
Internet
  -> router/firewall
    -> host firewall
      -> patched service
        -> strong auth
          -> least privilege
            -> logs/alerts
              -> backup/recovery
```

If an attacker gets past one layer, another should slow, limit, or expose them.

For your home lab:

- Don't expose services you don't need.
- Use strong authentication.
- Keep the system updated.
- Keep logs.
- Practice restoring/rebuilding.

This is why MiniSOC matters: logs are one layer in a deeper defense.

---

## 8. A tiny threat model

A threat model is a short, honest document. For a small lab, keep it simple.

Use this structure:

```text
System:      What is in scope?
Assets:      What matters?
Entry points: How can someone/something interact with it?
Threats:     What could go wrong?
Controls:    What reduces risk now?
Gaps:        What is missing?
Detections:  How would I notice?
```

Example (home laptop running SSH for practice):

| Field | Value |
|---|---|
| Asset | Laptop, user account, SSH service, logs |
| Entry point | SSH port, local login, browser downloads |
| Threat | Password guessing against SSH |
| Vulnerability | Weak password or password auth enabled |
| Control | Key auth, fail2ban/limits, firewall |
| Detection | Repeated failed logins in auth logs |
| Gap | No alerting yet |

This is enough to start. You will make a real one in Lab 02.

---

## 9. Map to MITRE ATT&CK (lightly)

MITRE ATT&CK is a catalog of attacker behaviors (tactics and techniques). It helps you
describe detections in a common language.

You do not need to memorize it. Use it as a map:

| Behavior | ATT&CK idea |
|---|---|
| Port scan | Reconnaissance / Discovery |
| SSH brute force | Credential Access |
| New admin user | Persistence / Privilege Escalation |
| Suspicious outbound beacon | Command and Control |

In MiniSOC, every detection rule should name the behavior it is trying to catch.

---

## 10. Common beginner mistakes

- **Tool-first thinking:** "I need 20 tools" instead of "I need to understand this system."
- **No baseline:** you can't spot abnormal if you never observed normal.
- **Overexposure:** leaving services open "just to test" and forgetting them.
- **Weak secrets:** reused passwords, tokens in notes, keys in repos.
- **No evidence:** doing labs without saving outputs and conclusions.
- **Studying only offense:** attacking demos without learning logs, controls, and response.

---

## Recap

- Security protects assets by reducing risk.
- CIA tells you what protection means.
- AAA tells you who got in and what they did.
- Risk = likelihood x impact.
- Controls can prevent, detect, or correct.
- Defense in depth assumes failures.
- A threat model keeps your work focused.

## Next

Do [Lab 02 — Build a tiny threat model](../labs/lab-02-threat-model.md). You will turn this lesson into
the MiniSOC threat model v1: assets, entry points, threats, controls, gaps, and the
detections you need next.
