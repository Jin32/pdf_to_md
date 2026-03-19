#!/usr/bin/env python3
"""Convert all PDFs in input/ folder to Markdown."""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.mineru_client import MinerUClient
from src.converter import BatchConverter


def main():
    """Main entry point."""
    # Load environment
    load_dotenv()
    token = os.getenv("MINERU_API_TOKEN")

    if not token:
        print("ERROR: MINERU_API_TOKEN not found in .env file")
        print("Please create .env file with your API token:")
        print("  cp .env.example .env")
        print("  # Edit .env and add your MINERU_API_TOKEN")
        return 1

    # Initialize converter
    try:
        client = MinerUClient(token)
        converter = BatchConverter(client)

        # Run conversion
        print("Starting PDF to Markdown conversion...")
        results = converter.convert_all()

        # Print summary
        print(f"\nConversion complete:")
        print(f"  Success: {results['success']}")
        print(f"  Skipped: {results['skipped']}")
        print(f"  Failed: {results['failed']}")

        return 0 if results['failed'] == 0 else 1

    except Exception as e:
        print(f"ERROR: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
