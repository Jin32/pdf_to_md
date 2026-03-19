"""MinerU API client for PDF to Markdown conversion."""

import os
import time
import json
import requests
import zipfile
from pathlib import Path
from typing import Optional, Dict, List


class MinerUClient:
    """Client for MinerU PDF extraction API."""

    BASE_URL = "https://mineru.net/api/v4"

    def __init__(self, token: str):
        """Initialize MinerU client with API token.

        Args:
            token: MinerU API token from https://mineru.net
        """
        self.token = token
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

    def upload_and_extract(self, file_path: str, output_dir: str = "output",
                          model_version: str = "pipeline", language: str = "en",
                          wait_completion: bool = True, poll_interval: int = 10) -> Dict:
        """Upload PDF and extract content.

        Args:
            file_path: Path to PDF file
            output_dir: Directory to save extracted content
            model_version: "pipeline" or "vlm"
            language: "en" or "ch"
            wait_completion: Wait for extraction to complete
            poll_interval: Seconds between status checks

        Returns:
            Dict with status, batch_id, output_dir, and result
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        print(f"[MinerU] Processing: {file_path.name}")

        # Step 1: Get upload URL
        print(f"[MinerU] Getting upload URL...")
        upload_response = self._get_upload_urls_batch([{
            "name": file_path.name,
            "data_id": file_path.stem
        }])

        batch_id = upload_response["data"]["batch_id"]
        upload_url = upload_response["data"]["file_urls"][0]

        print(f"[MinerU] Batch ID: {batch_id}")
        print(f"[MinerU] Uploading file...")

        # Step 2: Upload file to OSS
        with open(file_path, "rb") as f:
            requests.put(upload_url, data=f)

        print(f"[MinerU] File uploaded, waiting for auto-processing...")

        # Step 3: Wait for completion
        if wait_completion:
            print(f"[MinerU] Waiting for completion...")
            result = self._wait_for_batch_completion(batch_id, poll_interval)

            # Download results
            output_path = Path(output_dir) / file_path.stem
            output_path.mkdir(parents=True, exist_ok=True)

            print(f"[MinerU] Downloading results to {output_path}")
            self._download_result(result["full_zip_url"], output_path)

            return {
                "status": "success",
                "batch_id": batch_id,
                "output_dir": str(output_path),
                "result": result
            }
        else:
            return {
                "status": "pending",
                "batch_id": batch_id
            }

    def _get_upload_urls_batch(self, files: List[Dict]) -> Dict:
        """Get batch upload URLs."""
        url = f"{self.BASE_URL}/file-urls/batch"
        data = {"files": files}
        response = requests.post(url, headers=self.headers, json=data)
        response.raise_for_status()
        return response.json()

    def _wait_for_batch_completion(self, batch_id: str, poll_interval: int = 10) -> Dict:
        """Wait for batch extraction to complete."""
        url = f"{self.BASE_URL}/extract-results/batch/{batch_id}"

        while True:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            result = response.json()

            batch_data = result["data"]

            for file_result in batch_data.get("extract_result", []):
                state = file_result.get("state", "")

                if state == "done":
                    return file_result
                elif state == "failed":
                    raise Exception(f"Extraction failed: {file_result.get('err_msg', 'Unknown error')}")

            progress = file_result.get("extract_progress", {})
            if progress:
                extracted = progress.get("extracted_pages", 0)
                total = progress.get("total_pages", 0)
                print(f"[MinerU] Progress: {extracted}/{total} pages")

            time.sleep(poll_interval)

    def _download_result(self, zip_url: str, output_dir: Path):
        """Download and extract result ZIP."""
        response = requests.get(zip_url)
        response.raise_for_status()

        zip_path = output_dir / "result.zip"
        with open(zip_path, "wb") as f:
            f.write(response.content)

        # Extract
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(output_dir)

        # Clean up
        zip_path.unlink()
        print(f"[MinerU] Extracted to: {output_dir}")
