# Networking cheatsheet

## Core questions

- What is the source/destination IP?
- What port/service is involved?
- Which protocol is carrying it?
- Is this normal for this host?

## Common ports

| Port | Service | Notes |
|---:|---|---|
| 22 | SSH | Remote admin; watch brute force |
| 53 | DNS | Name resolution; UDP/TCP |
| 80 | HTTP | Cleartext web |
| 443 | HTTPS | TLS web |
| 25/465/587 | SMTP | Mail sending |
| 110/995 | POP3 | Mail retrieval |
| 143/993 | IMAP | Mail retrieval |
| 3389 | RDP | Windows remote desktop |
| 5432 | PostgreSQL | Database |
| 3306 | MySQL | Database |

## Useful commands

```bash
ip -brief addr
ip route
ss -tuln
dig example.com A +short
curl -v https://example.com -o /dev/null
```

## TCP flags to recognize

- **SYN** — start connection
- **SYN-ACK** — accept
- **ACK** — acknowledge
- **FIN** — close gracefully
- **RST** — abort/reset

## Red flags

- Unexpected listening port
- DNS to strange domain
- Many failed logins
- Large outbound transfer
- Service reachable that should be local-only
