#!/usr/bin/env python3
"""Small fail-closed CONNECT proxy. Exact domains only; DNS IPs must be public."""
import ipaddress
import socket
import sys
import threading


def vetted_addresses(host, allowed):
    host = host.rstrip(".").lower()
    if host not in allowed:
        return []
    try:
        addresses = sorted({item[4][0] for item in socket.getaddrinfo(host, None)})
        return addresses if addresses and all(ipaddress.ip_address(ip).is_global for ip in addresses) else []
    except (OSError, ValueError):
        return []


def connect_validated(host, port, allowed):
    addresses = vetted_addresses(host, allowed)
    if not addresses:
        raise PermissionError("destination denied by proxy policy")
    # create_connection receives a literal checked IP, so it cannot resolve host again.
    upstream = socket.create_connection((addresses[0], int(port)), timeout=10)
    # Bound connection setup, but do not time out a quiet long-lived CONNECT/SSE tunnel.
    upstream.settimeout(None)
    return upstream


def serve(client, allowed):
    try:
        request = client.recv(8192).decode("latin1")
        first = request.splitlines()[0].split()
        if len(first) != 3 or first[0].upper() != "CONNECT" or ":" not in first[1]:
            client.sendall(b"HTTP/1.1 403 Forbidden\r\n\r\n")
            return
        host, port = first[1].rsplit(":", 1)
        if not port.isdigit() or int(port) not in (80, 443):
            client.sendall(b"HTTP/1.1 403 Forbidden\r\n\r\n")
            return
        try:
            upstream = connect_validated(host, port, allowed)
        except PermissionError:
            client.sendall(b"HTTP/1.1 403 Forbidden\r\n\r\n")
            return
        client.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
        def relay(src, dst):
            try:
                while True:
                    data = src.recv(65536)
                    if not data:
                        break
                    dst.sendall(data)
            except OSError:
                pass
            finally:
                try:
                    dst.shutdown(socket.SHUT_WR)
                except OSError:
                    pass
        a = threading.Thread(target=relay, args=(client, upstream))
        a.start()
        relay(upstream, client)
        a.join()
        upstream.close()
    except (OSError, IndexError, ValueError):
        try:
            client.sendall(b"HTTP/1.1 502 Bad Gateway\r\n\r\n")
        except OSError:
            pass
    finally:
        client.close()


if __name__ == "__main__":
    names = {x.strip().lower().rstrip(".") for x in sys.argv[1:] if x.strip()}
    if not names or any("*" in n or "/" in n for n in names):
        raise SystemExit("proxy requires exact DNS names")
    server = socket.socket()
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("0.0.0.0", 3128))
    server.listen()
    while True:
        conn, _ = server.accept()
        threading.Thread(target=serve, args=(conn, names), daemon=True).start()
