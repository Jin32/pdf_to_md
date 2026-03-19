#!/usr/bin/env python3
"""Check conversion status and view logs."""

import json
import sys
from pathlib import Path


def main():
    """Display conversion status."""
    log_path = Path("logs/conversion_status.json")

    if not log_path.exists():
        print("No conversions yet.")
        return 0

    with open(log_path, encoding='utf-8') as f:
        status = json.load(f)

    if not status:
        print("No conversions yet.")
        return 0

    success = sum(1 for v in status.values() if v.get("status") == "success")
    failed = sum(1 for v in status.values() if v.get("status") == "error")
    total = len(status)

    print(f"Conversion Status")
    print(f"{'='*50}")
    print(f"Total conversions: {total}")
    print(f"Success: {success}")
    print(f"Failed: {failed}")

    if failed > 0:
        print(f"\nFailed conversions:")
        for name, info in sorted(status.items()):
            if info.get("status") == "error":
                error = info.get('error', 'Unknown error')
                print(f"  {name}: {error}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
