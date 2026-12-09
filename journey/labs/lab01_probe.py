#!/usr/bin/env python3
"""Lab 01 — a tiny, safe network probe (Python standard library only).

Usage:
    python3 lab01_probe.py example.com
    python3 lab01_probe.py example.com 443

What it does:
    1. Resolves a hostname (DNS).
    2. Times a TCP connection to port 443.
    3. Performs a TLS handshake and prints certificate details.
    4. Sends one HTTP HEAD request and prints the status line + headers.
    5. Closes cleanly.

What it does NOT do:
    - No port scanning, no brute force, no traffic to other hosts.
    - It connects once, to the host you name, on the port you name.

Educational notes are in the comments. Read the code after running it.
"""

from __future__ import annotations

import socket
import ssl
import sys
import time


def resolve(host: str) -> list[str]:
    """DNS resolution: name -> addresses. This is what happens before TCP."""
    print(f"[DNS] resolving {host} ...")
    start = time.perf_counter()
    infos = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
    elapsed = (time.perf_counter() - start) * 1000

    addresses = []
    for family, _, _, _, sockaddr in infos:
        ip = sockaddr[0]
        if ip not in addresses:
            addresses.append(ip)
            kind = "IPv6" if family == socket.AF_INET6 else "IPv4"
            print(f"      {kind}: {ip}")

    print(f"      took {elapsed:.1f} ms")
    return addresses


def tcp_connect(host: str, port: int, timeout: float = 5.0) -> tuple[socket.socket, float]:
    """TCP connect: the kernel performs the SYN / SYN-ACK / ACK handshake."""
    print(f"[TCP] connecting to {host}:{port} ...")
    start = time.perf_counter()
    sock = socket.create_connection((host, port), timeout=timeout)
    elapsed = (time.perf_counter() - start) * 1000
    print(f"      connected in {elapsed:.1f} ms")
    return sock, elapsed


def inspect_tls(sock: socket.socket, host: str) -> ssl.SSLSocket:
    """Wrap the TCP socket in TLS. SNI (server_hostname) tells the server which cert."""
    print("[TLS] handshaking ...")
    context = ssl.create_default_context()  # verifies the certificate chain + hostname
    tls = context.wrap_socket(sock, server_hostname=host)  # SNI is required for shared IPs

    cipher = tls.cipher()
    print(f"      version: {tls.version()}")
    if cipher:
        print(f"      cipher:  {cipher[0]}")

    cert = tls.getpeercert()
    if cert:
        subject = dict(x[0] for x in cert.get("subject", ()))
        issuer = dict(x[0] for x in cert.get("issuer", ()))
        print(f"      subject: {subject.get('commonName', '?')}")
        print(f"      issuer:  {issuer.get('organizationName', issuer.get('commonName', '?'))}")
        print(f"      expires: {cert.get('notAfter', '?')}")
        san = cert.get("subjectAltName", ())
        names = [value for kind, value in san if kind in ("DNS", "IP Address")]
        if names:
            print(f"      SANs:    {', '.join(names[:5])}{' ...' if len(names) > 5 else ''}")

    return tls


def http_head(tls: ssl.SSLSocket, host: str) -> None:
    """Send one HTTP HEAD request. HEAD = headers only, no body."""
    print("[HTTP] sending HEAD / ...")
    request = (
        f"HEAD / HTTP/1.1\r\n"
        f"Host: {host}\r\n"
        f"User-Agent: lab01-probe/1.0\r\n"
        f"Connection: close\r\n"
        f"\r\n"
    )
    tls.sendall(request.encode("ascii"))

    # Read until the server closes (Connection: close) or we hit a small cap.
    response = b""
    while len(response) < 8192:
        chunk = tls.recv(4096)
        if not chunk:
            break
        response += chunk

    text = response.decode("utf-8", errors="replace")
    lines = text.split("\r\n")
    print(f"      {lines[0] if lines else '(empty response)'}")
    for line in lines[1:]:
        if not line:
            break
        print(f"      {line}")


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print(__doc__)
        return 2

    host = sys.argv[1]
    try:
        port = int(sys.argv[2]) if len(sys.argv) == 3 else 443
    except ValueError:
        print("Port must be a number, e.g. 443")
        return 2

    if not (1 <= port <= 65535):
        print("Port must be between 1 and 65535")
        return 2

    print(f"=== Safe probe: {host}:{port} ===\n")
    try:
        resolve(host)
        sock, _ = tcp_connect(host, port)
        try:
            tls = inspect_tls(sock, host)
            try:
                http_head(tls, host)
            finally:
                tls.close()
        finally:
            # If TLS failed, the raw socket may still need closing.
            try:
                sock.close()
            except OSError:
                pass
    except socket.gaierror as exc:
        print(f"[!] DNS failed: {exc}")
        return 1
    except (socket.timeout, TimeoutError):
        print("[!] Connection timed out")
        return 1
    except ssl.SSLError as exc:
        print(f"[!] TLS failed: {exc}")
        return 1
    except OSError as exc:
        print(f"[!] Network error: {exc}")
        return 1

    print("\n=== done ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
