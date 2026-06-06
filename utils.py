"""
Utility functions for input validation, DNS resolution, and banner grabbing.
"""

import socket
import re
import time


def validate_target(target):
    """
    Validate that the target is a reasonable IP address or domain name.

    Performs basic format validation (not connectivity check).

    Args:
        target (str): IP address or domain name

    Returns:
        bool: True if target format is valid
    """
    if not target or len(target) > 255:
        return False

    # Check if it's an IP address (IPv4)
    ip_pattern = r'^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$'
    match = re.match(ip_pattern, target)
    if match:
        # Validate each octet is 0-255
        for octet in match.groups():
            if int(octet) < 0 or int(octet) > 255:
                return False
        return True

    # Check if it's a domain name (basic)
    domain_pattern = r'^([a-zA-Z0-9]([a-zA-Z0-9-]*[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$'
    if re.match(domain_pattern, target):
        return True

    # Also accept single hostnames like "localhost"
    hostname_pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9-]*[a-zA-Z0-9])?$'
    if re.match(hostname_pattern, target):
        return True

    return False


def resolve_target(target):
    """
    Resolve a hostname to an IP address.

    Args:
        target (str): IP address or domain name

    Returns:
        str: Resolved IP address, or None on failure
    """
    try:
        ip = socket.gethostbyname(target)
        return ip
    except socket.gaierror:
        return None


def parse_ports(port_str):
    """
    Parse a port specification string into a list of port numbers.

    Accepts formats:
    - Single port: "80"
    - Range: "1-1000"
    - Comma-separated: "22,80,443"
    - Mixed: "22,80-100,443"

    Args:
        port_str (str): Port specification string

    Returns:
        list: Sorted list of unique port numbers
    """
    if not port_str:
        return []

    ports = set()
    parts = port_str.split(",")

    for part in parts:
        part = part.strip()

        if not part:
            continue

        if "-" in part:
            # Range format: "1-1000"
            try:
                start, end = part.split("-", 1)
                start, end = int(start.strip()), int(end.strip())

                # Validate range
                if start < 1 or end > 65535 or start > end:
                    print(f"[!] Invalid port range: {part} (must be 1-65535)")
                    continue

                ports.update(range(start, end + 1))

            except ValueError:
                print(f"[!] Invalid port range format: {part}")
                continue

        else:
            # Single port
            try:
                port = int(part)

                if port < 1 or port > 65535:
                    print(f"[!] Invalid port number: {part} (must be 1-65535)")
                    continue

                ports.add(port)

            except ValueError:
                print(f"[!] Invalid port: {part}")
                continue

    return sorted(ports)


def grab_banner(host, port, timeout=1.0):
    """
    Attempt to grab a service banner from an open port.

    Sends a probe and reads the response to identify the service.

    Args:
        host (str): Target IP address
        port (int): Target port number
        timeout (float): Socket timeout in seconds

    Returns:
        str: Banner text (first 100 chars), or None on failure
    """
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect((host, port))

        # Send appropriate probe based on common service expectations
        if port == 80 or port == 8080 or port == 8000:
            # HTTP — send a minimal HEAD request
            sock.send(b"HEAD / HTTP/1.0\r\n\r\n")
        elif port == 21:
            # FTP — send a simple command to get a response
            sock.send(b"HELP\r\n")
        elif port == 25 or port == 587:
            # SMTP — send EHLO
            sock.send(b"EHLO scanner\r\n")
        elif port == 110:
            # POP3
            sock.send(b"CAPA\r\n")
        elif port == 143:
            # IMAP
            sock.send(b"A1 CAPABILITY\r\n")
        else:
            # Generic — send a newline to elicit response
            sock.send(b"\r\n")

        # Small delay for service to respond
        time.sleep(0.2)

        # Read up to 1024 bytes
        banner = sock.recv(1024)
        sock.close()

        if banner:
            # Decode and clean up
            text = banner.decode("utf-8", errors="ignore").strip()
            # Take only the first line or first 100 characters
            first_line = text.split("\r\n")[0].split("\n")[0]
            return first_line[:100]

        return None

    except (socket.timeout, ConnectionResetError, OSError, UnicodeDecodeError):
        return None