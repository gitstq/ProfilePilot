"""
Entry point for running ProfilePilot as a module.

Allows execution via: python -m profilepilot
"""

import sys

from profilepilot.cli import main

if __name__ == "__main__":
    sys.exit(main())
