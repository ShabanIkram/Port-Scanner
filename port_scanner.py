#!/usr/bin/env python3
"""
Port Scanner — A beginner-friendly TCP port scanner for cybersecurity students.
Author: [Your Name]
Version: 1.0.0
License: MIT

This tool is intended for educational purposes and authorized security testing only.
"""

import sys
import argparse
from datetime import datetime

from banner import display_banner
from scanner import PortScanner
from utils import parse_ports, resolve_target, validate_target
from reporting import Reporter


def parse_arguments():
    """Parse and return command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Port Scanner — Educational TCP Port Scanner for CEH Students",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python port_scanner.py -t 192.168.1.1 -p 80
  python port_scanner.py -t scanme.nmap.org --common
  python port_scanner.py -t 10.0.0.1 -p 1-1000 -T 100 -o results.json
  python port_scanner.py -t example.com -p 22,80,443,8080 --banner --verbose
        """
    )

    # Required target argument
    parser.add_argument(
        "-t", "--target",
        required=True,
        help="Target IP address or domain name (e.g., 192.168.1.1 or scanme.nmap.org)"
    )

    # Port specification (mutually exclusive group)
    port_group = parser.add_mutually_exclusive_group()
    port_group.add_argument(
        "-p", "--ports",
        help="Port(s) to scan. Use format: 80 (single), 1-1000 (range), or 22,80,443 (list)"
    )
    port_group.add_argument(
        "--common",
        action="store_true",
        help="Scan the top 100 most common ports"
    )

    # Optional arguments
    parser.add_argument(
        "-T", "--threads",
        type=int,
        default=50,
        help="Number of threads to use (default: 50)"
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=1.0,
        help="Socket timeout in seconds (default: 1.0)"
    )
    parser.add_argument(
        "--banner",
        action="store_true",
        help="Enable banner grabbing on open ports"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show detailed output including closed/filtered ports"
    )
    parser.add_argument(
        "-o", "--output",
        help="Save results to a file (.txt, .json, or .csv extension)"
    )

    return parser.parse_args()


def main():
    """Main entry point for the port scanner."""
    # Display the ASCII banner
    display_banner()

    # Parse command-line arguments
    args = parse_arguments()

    # --- Input Validation ---
    # Validate and resolve the target
    if not validate_target(args.target):
        print(f"[!] Invalid target: {args.target}")
        print("[!] Please provide a valid IP address or domain name.")
        sys.exit(1)

    target_ip = resolve_target(args.target)
    if not target_ip:
        print(f"[!] Could not resolve target: {args.target}")
        sys.exit(1)

    print(f"[*] Target: {args.target} -> {target_ip}")

    # Parse ports
    if args.common:
        # Use the top 100 common ports
        from services import COMMON_PORTS
        ports = list(COMMON_PORTS.keys())
        print(f"[*] Mode: Scanning top {len(ports)} common ports")
    else:
        ports = parse_ports(args.ports)
        if not ports:
            print("[!] No valid ports specified. Use -p or --common.")
            sys.exit(1)
        print(f"[*] Ports to scan: {len(ports)}")

    print(f"[*] Threads: {args.threads}  |  Timeout: {args.timeout}s")
    if args.banner:
        print("[*] Banner grabbing: Enabled")
    print("-" * 50)

    # --- Start the Scan ---
    scanner = PortScanner(
        target=target_ip,
        ports=ports,
        threads=args.threads,
        timeout=args.timeout,
        grab_banner=args.banner,
        verbose=args.verbose
    )

    start_time = datetime.now()
    scanner.run()
    end_time = datetime.now()

    scan_duration = (end_time - start_time).total_seconds()

    # --- Reporting ---
    reporter = Reporter(
        target=args.target,
        target_ip=target_ip,
        open_ports=scanner.open_ports,
        closed_count=scanner.closed_count,
        filtered_count=scanner.filtered_count,
        total_scanned=len(ports),
        duration=scan_duration,
        banner_grabbed=args.banner,
        verbose=args.verbose
    )

    # Display results in terminal
    reporter.display_table()

    # Save to file if requested
    if args.output:
        reporter.save_to_file(args.output)

    print("\n[*] Scan complete. Happy hacking (ethically)!")
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[!] Scan interrupted by user. Exiting...")
        sys.exit(1)
    except PermissionError:
        print("\n[!] Permission denied. Run with appropriate privileges.")
        sys.exit(1)
    except Exception as e:
        print(f"\n[!] Unexpected error: {e}")
        sys.exit(1)