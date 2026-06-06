"""
ASCII art banner displayed at tool startup.
"""


BANNER = r"""
╔══════════════════════════════════════════════════════════════╗
                  _                                         
                 | |                                        
 _ __   ___  _ __| |_   ___  ___ __ _ _ __  _ __   ___ _ __ 
| '_ \ / _ \| '__| __| / __|/ __/ _` | '_ \| '_ \ / _ \ '__|
| |_) | (_) | |  | |_  \__ \ (_| (_| | | | | | | |  __/ |   
| .__/ \___/|_|   \__| |___/\___\__,_|_| |_|_| |_|\___|_|   
| |                                                         
|_|                                                         
                                                            
                                                            
                                                            
                                                            
                                                            
                                                            
                                                            
                                                                ║
╠══════════════════════════════════════════════════════════════╣
║  Port Scanner v1.0.0                                        ║
║  Author: [Shelby]                                        ║
║  Purpose: Educational TCP Port Scanner for CEH Students     ║
║  License: MIT — For authorized testing and learning only    ║
╚══════════════════════════════════════════════════════════════╝
"""

DISCLAIMER = """
[!] LEGAL DISCLAIMER
[!] This tool is intended SOLELY for educational purposes and
[!] authorized security testing. You must have explicit written
[!] permission before scanning any system you do not own.
[!] Unauthorized scanning may violate computer fraud laws.
[!] By using this tool, you accept full responsibility.
"""


def display_banner():
    """Print the ASCII art banner and disclaimer to the console."""
    print(BANNER)
    print(DISCLAIMER)
    print()