"""
Core scanning module — handles TCP connect scans with multithreading.
"""

import socket
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from services import get_service_name
from utils import grab_banner


class PortScanner:
    """
    Performs TCP connect scans against a target host.

    Attributes:
        target (str): Target IP address
        ports (list): List of port numbers to scan
        threads (int): Number of concurrent threads
        timeout (float): Socket timeout in seconds
        grab_banner (bool): Whether to attempt banner grabbing
        verbose (bool): Show all ports including closed/filtered
        open_ports (list): Results of open ports found
        closed_count (int): Number of closed ports
        filtered_count (int): Number of filtered ports
    """

    def __init__(self, target, ports, threads=50, timeout=1.0,
                 grab_banner=False, verbose=False):
        """Initialize the scanner with target and configuration."""
        self.target = target
        self.ports = ports
        self.threads = threads
        self.timeout = timeout
        self.grab_banner = grab_banner
        self.verbose = verbose

        # Results storage
        self.open_ports = []       # List of (port, service, banner) tuples
        self.closed_count = 0
        self.filtered_count = 0

    def _scan_port(self, port):
        """
        Scan a single TCP port.

        Attempts a TCP connection using connect_ex() which returns 0 on success.
        Classifies the port as OPEN, CLOSED, or FILTERED.

        Args:
            port (int): The port number to scan

        Returns:
            tuple: (port, status, banner) where status is "OPEN", "CLOSED", or "FILTERED"
        """
        try:
            # Create a TCP socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)

            # Attempt connection — returns 0 if successful
            result = sock.connect_ex((self.target, port))
            sock.close()

            if result == 0:
                # Port is open — attempt banner grab if enabled
                banner = None
                if self.grab_banner:
                    banner = grab_banner(self.target, port, self.timeout)

                # Look up the service name from the port number
                service = get_service_name(port)
                return (port, "OPEN", service, banner)

            elif result == 111:  # Connection refused
                if self.verbose:
                    service = get_service_name(port)
                    return (port, "CLOSED", service, None)
                return (port, "CLOSED", None, None)

            else:
                # Connection timeout or other error — likely filtered
                if self.verbose:
                    service = get_service_name(port)
                    return (port, "FILTERED", service, None)
                return (port, "FILTERED", None, None)

        except socket.gaierror:
            # DNS resolution error — should be caught earlier but handle gracefully
            return (port, "ERROR", None, None)
        except Exception:
            return (port, "ERROR", None, None)

    def run(self):
        """
        Execute the scan using a thread pool.

        Distributes all ports across a configurable number of threads.
        Processes results as they complete and updates counts.
        """
        # Track progress
        completed = 0
        total_ports = len(self.ports)
        print(f"[*] Starting scan of {total_ports} ports...")

        # Use ThreadPoolExecutor for concurrent scanning
        with ThreadPoolExecutor(max_workers=self.threads) as executor:
            # Submit all scan tasks
            future_to_port = {
                executor.submit(self._scan_port, port): port
                for port in self.ports
            }

            # Process results as they complete
            for future in as_completed(future_to_port):
                port, status, service, banner = future.result()
                completed += 1

                if status == "OPEN":
                    self.open_ports.append((port, service, banner))
                    # Print open ports immediately (user wants to see these)
                    if banner:
                        print(f"  [+] Port {port:5}/tcp  OPEN  {service or 'unknown':10}  "
                              f"Banner: {banner[:60]}")
                    else:
                        print(f"  [+] Port {port:5}/tcp  OPEN  {service or 'unknown'}")

                elif status == "CLOSED":
                    self.closed_count += 1
                    if self.verbose:
                        print(f"  [-] Port {port:5}/tcp  CLOSED  {service or 'unknown'}")

                elif status == "FILTERED":
                    self.filtered_count += 1
                    if self.verbose:
                        print(f"  [?] Port {port:5}/tcp  FILTERED  {service or 'unknown'}")

                # Show progress indicator
                if completed % 50 == 0 or completed == total_ports:
                    print(f"\r[*] Progress: {completed}/{total_ports} ports scanned "
                          f"({self.open_ports} open so far)", end="", flush=True)

        print()  # Newline after progress indicator