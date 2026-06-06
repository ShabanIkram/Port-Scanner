# Port Scanner — Educational TCP Port Scanner for CEH Students

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Stable-brightgreen)

A command-line TCP port scanner built for **CEH (Certified Ethical Hacker)** students and cybersecurity beginners. This tool is designed to be **simple**, **readable**, and **well-documented** so students can understand core networking concepts and ethical hacking methodologies.

---

## Project Overview

This port scanner performs TCP Connect scans against a target host and identifies open ports. It supports single ports, port ranges, comma-separated lists, and common ports scanning. Results are displayed in a clean table format and can be exported to TXT, JSON, or CSV files.

**Why this project?**
- Hands-on learning of TCP/IP networking and socket programming
- Understand the reconnaissance phase of penetration testing
- Build a portfolio-worthy cybersecurity tool from scratch
- Learn multithreading for performance optimization

---

## Features

- **Target Input** — Accept IP addresses or domain names with validation
- **Flexible Port Specification** — Single port, range (1-1000), list (22,80,443), or top 100 common ports
- **TCP Connect Scanning** — Uses Python sockets with `connect_ex()` for reliable detection
- **Service Detection** — Identifies 200+ common services by port number
- **Banner Grabbing** — Optional service fingerprinting via protocol-aware probes
- **Multithreading** — Configurable thread count for faster scans (default: 50)
- **Clean Terminal Output** — Formatted table showing open ports, services, and banners
- **Export Results** — Save to TXT, JSON, or CSV format
- **Verbose Mode** — Show closed and filtered ports for detailed analysis
- **Progress Indicator** — Real-time feedback during long scans
- **Error Handling** — Graceful handling of invalid hosts, DNS failures, timeouts, and interrupts
- **ASCII Banner** — Professional startup display with legal disclaimer
- **PEP-8 Compliant** — Clean, commented, modular code

---

## Installation

### Prerequisites

- **Python 3.8+** ([Download](https://python.org))
- No external libraries required for core functionality

### Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/port-scanner.git
cd port-scanner

# (Optional) Create a virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Install optional dependencies (for colored output)
pip install -r requirements.txt