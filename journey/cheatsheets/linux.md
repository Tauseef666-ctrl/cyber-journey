# Linux cheatsheet

## Navigation

```bash
pwd
ls -la
cd /path
find . -name '*.log'
```

## Files

```bash
cat file.txt
less file.txt
tail -n 50 /var/log/auth.log
grep "Failed" /var/log/auth.log
```

## Permissions

```bash
ls -l
chmod 640 file
chown user:group file
```

Permission bits: `r=4 w=2 x=1`.

## Processes/services

```bash
ps aux
top
systemctl status ssh
journalctl -u ssh --since "1 hour ago"
```

## Networking

```bash
ip a
ip route
ss -tuln
```

## Safety

- Read commands before running with `sudo`.
- Prefer inspecting (`ls`, `cat`, `ss`) before changing (`rm`, `chmod`, `systemctl`).
- Keep evidence copies before modifying logs/configs.
