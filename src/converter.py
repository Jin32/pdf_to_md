"""Batch PDF conversion orchestrator."""

import json
import time
from pathlib import Path
from typing import Dict, List, Tuple

from config.settings import INPUT_DIR, OUTPUT_DIR, LOG_DIR, DELAY_BETWEEN_CONVERSIONS


class BatchConverter:
    """Orchestrates batch PDF to Markdown conversion."""

    def __init__(self, client):
        """Initialize converter with MinerU client.

        Args:
            client: MinerUClient instance
        """
        self.client = client
        self.input_dir = Path(INPUT_DIR)
        self.output_dir = Path(OUTPUT_DIR)
        self.log_dir = Path(LOG_DIR)
        self.log_path = self.log_dir / "conversion_status.json"

        # Create directories
        self.input_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def load_log(self) -> Dict:
        """Load conversion status log."""
        if self.log_path.exists():
            with open(self.log_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            # Handle both list (old format) and dict (new format)
            if isinstance(data, list):
                return {}
            return data
        return {}

    def save_log(self, log: Dict):
        """Save conversion status log."""
        self.log_dir.mkdir(parents=True, exist_ok=True)
        with open(self.log_path, 'w', encoding='utf-8') as f:
            json.dump(log, f, ensure_ascii=False, indent=2)

    def discover_pending_pdfs(self) -> List[Tuple[str, Path]]:
        """Find PDFs that haven't been converted yet.

        Returns:
            List of (filename_stem, pdf_path) tuples
        """
        pending = []

        for pdf_path in sorted(self.input_dir.glob('*.pdf'), key=lambda p: p.name):
            stem = pdf_path.stem
            out_path = self.output_dir / stem

            # Skip if already converted (has full.md)
            if out_path.exists() and any(out_path.rglob('full.md')):
                continue

            pending.append((stem, pdf_path))

        return pending

    def convert_single(self, pdf_path: Path) -> Dict:
        """Convert a single PDF file.

        Args:
            pdf_path: Path to PDF file

        Returns:
            Dict with conversion result
        """
        stem = pdf_path.stem

        if not pdf_path.exists():
            return {
                "status": "error",
                "error": f"File not found: {pdf_path}"
            }

        try:
            result = self.client.upload_and_extract(
                str(pdf_path),
                output_dir=str(self.output_dir),
                model_version='pipeline',
                language='en',
                wait_completion=True,
                poll_interval=10
            )

            # Verify output
            out_path = self.output_dir / stem
            md_files = list(out_path.rglob('full.md'))

            if md_files:
                return {
                    "status": "success",
                    "batch_id": result.get('batch_id'),
                    "output_dir": str(out_path)
                }
            else:
                return {
                    "status": "error",
                    "error": "No full.md found in output"
                }

        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }

    def convert_all(self) -> Dict:
        """Convert all pending PDFs.

        Returns:
            Dict with summary: {success, skipped, failed}
        """
        log = self.load_log()
        pending = self.discover_pending_pdfs()

        success = skipped = failed = 0

        print(f"\n{'='*55}")
        print(f"  Pending PDFs: {len(pending)}")
        print(f"{'='*55}")

        for stem, pdf_path in pending:
            out_path = self.output_dir / stem

            # Double-check not already converted
            if out_path.exists() and any(out_path.rglob('full.md')):
                print(f"  [SKIP] {stem}")
                skipped += 1
                continue

            print(f"  [RUN ] {stem}...", flush=True)

            result = self.convert_single(pdf_path)

            if result["status"] == "success":
                print(f"  [OK  ] {stem}")
                log[stem] = {
                    "status": "success",
                    "batch_id": result.get("batch_id")
                }
                success += 1
            else:
                print(f"  [FAIL] {stem}: {result.get('error', 'Unknown error')}")
                log[stem] = {
                    "status": "error",
                    "error": result.get("error")
                }
                failed += 1

            self.save_log(log)
            time.sleep(DELAY_BETWEEN_CONVERSIONS)

        print(f"\n{'='*55}")
        print(f"  DONE: {success} ok / {skipped} skipped / {failed} failed")
        print(f"  Log : {self.log_path}")
        print(f"{'='*55}")

        return {
            "success": success,
            "skipped": skipped,
            "failed": failed
        }
