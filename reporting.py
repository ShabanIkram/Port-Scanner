"""
Reporting module — handles terminal output, file export (TXT, JSON, CSV).
"""

import json
import csv
import os
from datetime import datetime


class Reporter:
    """
    Formats and displays scan results, and handles file export.

    Attributes:
        target (str): Original target (hostname or IP)
        target_ip (str): Resolved IP address
        open_ports (list): List of (port, service, banner) tuples
        closed_count (int): Number of closed ports
        filtered_count (int): Number of filtered ports
        total_scanned (int): Total number of ports scanned
        duration (float): Scan duration in seconds
        banner_grabbed (bool): Whether banner grabbing was enabled
        verbose (bool): Whether verbose mode was used
    """

    def __init__(self, target, target_ip, open_ports, closed_count,
                 filtered_count, total_scanned, duration,
                 banner_grabbed=False, verbose=False):
        """Initialize the reporter with scan data."""
        self.target = target
        self.target_ip = target_ip
        self.open_ports = open_ports
        self.closed_count = closed_count
        self.filtered_count = filtered_count
        self.total_scanned = total_scanned
        self.duration = duration
        self.banner_grabbed = banner_grabbed
        self.verbose = verbose

    def display_table(self):
        """
        Display scan results in a clean, formatted table.

        Shows a summary header, the open ports table, and statistics.
        """
        # Summary header
        print("\n" + "=" * 60)
        print("  SCAN COMPLETE — " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        print("=" * 60)
        print(f"  Target:    {self.target} ({self.target_ip})")
        print(f"  Ports:     {self.total_scanned}")
        print(f"  Duration:  {self.duration:.2f} seconds")
        print("=" * 60)

        # Open ports table
        if self.open_ports:
            print("\n  OPEN PORTS:")
            print(f"  {'PORT':<10} {'SERVICE':<18} {'BANNER'}")
            print(f"  {'----':<10} {'-------':<18} {'------'}")

            for port, service, banner in self.open_ports:
                service_name = service if service else "unknown"
                if banner:
                    print(f"  {str(port):<10} {service_name:<18} {banner[:60]}")
                else:
                    print(f"  {str(port):<10} {service_name:<18} (no banner)")
        else:
            print("\n  [!] No open ports found.")

        # Statistics footer
        print("\n  " + "-" * 56)
        print(f"  Open:      {len(self.open_ports)}")
        print(f"  Closed:    {self.closed_count}")
        print(f"  Filtered:  {self.filtered_count}")
        print(f"  Total:     {self.total_scanned}")
        print("=" * 60)

    def save_to_file(self, filename):
        """
        Save scan results to a file.

        Supports TXT, JSON, and CSV formats based on file extension.

        Args:
            filename (str): Output file path
        """
        ext = os.path.splitext(filename)[1].lower()

        try:
            if ext == ".json":
                self._save_json(filename)
            elif ext == ".csv":
                self._save_csv(filename)
            else:
                self._save_txt(filename)

            print(f"[*] Results saved to: {filename}")

        except Exception as e:
            print(f"[!] Error saving file: {e}")

    def _save_txt(self, filename):
        """Save results as plain text format."""
        with open(filename, "w") as f:
            f.write("=" * 60 + "\n")
            f.write(" PORT SCANNER RESULTS\n")
            f.write("=" * 60 + "\n")
            f.write(f" Scan Date:   {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f" Target:      {self.target}\n")
            f.write(f" Target IP:   {self.target_ip}\n")
            f.write(f" Ports Scanned: {self.total_scanned}\n")
            f.write(f" Scan Duration: {self.duration:.2f}s\n")
            f.write("=" * 60 + "\n\n")

            if self.open_ports:
                f.write(" OPEN PORTS:\n")
                f.write(f" {'PORT':<10} {'SERVICE':<18} {'BANNER'}\n")
                f.write(f" {'----':<10} {'-------':<18} {'------'}\n")
                for port, service, banner in self.open_ports:
                    service_name = service if service else "unknown"
                    banner_text = banner[:60] if banner else "(no banner)"
                    f.write(f" {str(port):<10} {service_name:<18} {banner_text}\n")
            else:
                f.write(" No open ports found.\n")

            f.write("\n" + "-" * 60 + "\n")
            f.write(f" SUMMARY:\n")
            f.write(f"   Open:     {len(self.open_ports)}\n")
            f.write(f"   Closed:   {self.closed_count}\n")
            f.write(f"   Filtered: {self.filtered_count}\n")
            f.write(f"   Total:    {self.total_scanned}\n")
            f.write("=" * 60 + "\n")

    def _save_json(self, filename):
        """Save results as JSON format."""
        data = {
            "scan_metadata": {
                "tool": "Port Scanner v1.0.0",
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "duration_seconds": round(self.duration, 2)
            },
            "target": {
                "hostname": self.target,
                "ip_address": self.target_ip
            },
            "scan_summary": {
                "total_ports_scanned": self.total_scanned,
                "open_ports_count": len(self.open_ports),
                "closed_ports_count": self.closed_count,
                "filtered_ports_count": self.filtered_count
            },
            "open_ports": [
                {
                    "port": port,
                    "service": service if service else "unknown",
                    "banner": banner[:100] if banner else None
                }
                for port, service, banner in self.open_ports
            ]
        }

        with open(filename, "w") as f:
            json.dump(data, f, indent=4)

    def _save_csv(self, filename):
        """Save results as CSV format."""
        with open(filename, "w", newline="") as f:
            writer = csv.writer(f)

            # Header
            writer.writerow([
                "Target", "Target_IP", "Scan_Date",
                "Port", "Service", "Banner",
                "Status"
            ])

            # Open ports
            for port, service, banner in self.open_ports:
                writer.writerow([
                    self.target,
                    self.target_ip,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    port,
                    service if service else "unknown",
                    banner[:100] if banner else "",
                    "OPEN"
                ])

            # Add summary row if verbose or if no open ports
            if not self.open_ports:
                writer.writerow([
                    self.target,
                    self.target_ip,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "N/A",
                    "N/A",
                    "N/A",
                    "No open ports found"
                ])