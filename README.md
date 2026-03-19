# PDF to Markdown Converter

Convert PDF files to Markdown using the MinerU API.

## Features

- **Simple workflow**: Drop PDFs in `input/` folder, get Markdown in `output/` folder
- **Batch processing**: Convert multiple PDFs automatically
- **Idempotent**: Skip already-converted files, resume interrupted batches
- **Progress tracking**: Real-time status and detailed logs
- **Error handling**: Graceful failure handling with detailed error messages

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Token

```bash
cp .env.example .env
```

Edit `.env` and add your MinerU API token:

```
MINERU_API_TOKEN=your_token_here
```

Get your token from https://mineru.net

### 3. Verify Setup

```bash
python scripts/check_status.py
```

Should show "No conversions yet." if setup is correct.

## Usage

### Convert PDFs

1. Place PDF files in the `input/` folder
2. Run the converter:

```bash
python scripts/convert.py
```

3. Find converted Markdown files in `output/{filename}/full.md`

### Check Status

View conversion status and errors:

```bash
python scripts/check_status.py
```

## Output Structure

Each PDF generates a folder with:

```
output/{filename}/
├── full.md                    # Main Markdown content
├── layout.json               # Layout analysis metadata
├── images/                   # Extracted figures
└── *_content_list.json       # Structured content blocks
```

## Configuration

Edit `config/settings.py` to customize:

- `POLL_INTERVAL`: Seconds between API status checks (default: 10)
- `MODEL_VERSION`: "pipeline" or "vlm" (default: "pipeline")
- `LANGUAGE`: "en" or "ch" (default: "en")
- `DELAY_BETWEEN_CONVERSIONS`: Seconds between API calls (default: 2)

## Logs

- **Status log**: `logs/conversion_status.json` - Success/failure tracking
- **Console output**: Real-time progress with [OK], [FAIL], [SKIP] prefixes

## Troubleshooting

### "MINERU_API_TOKEN not found"

Make sure `.env` file exists and contains your token:

```bash
cat .env
# Should show: MINERU_API_TOKEN=your_token_here
```

### "File not found" errors

Verify PDFs are in the `input/` folder:

```bash
ls input/
```

### API errors

Check your token is valid at https://mineru.net

View detailed errors in `logs/conversion_status.json`

## Project Structure

```
pdf_convert_to_md/
├── input/                    # Drop PDFs here
├── output/                   # Markdown files appear here
├── logs/                     # Conversion logs
├── src/
│   ├── mineru_client.py     # MinerU API client
│   └── converter.py         # Batch conversion orchestrator
├── scripts/
│   ├── convert.py           # Main entry point
│   └── check_status.py      # Status viewer
├── config/
│   └── settings.py          # Configuration
├── requirements.txt         # Python dependencies
├── .env.example            # Token template
└── README.md               # This file
```

## Development

### Running Tests

```bash
# Test with a single PDF
cp /path/to/test.pdf input/
python scripts/convert.py

# Verify output
ls output/test/full.md
```

### Resuming Interrupted Batches

The converter automatically skips already-converted files. To resume:

```bash
python scripts/convert.py
```

It will only process new PDFs in the `input/` folder.

## API Reference

### MinerUClient

```python
from src.mineru_client import MinerUClient

client = MinerUClient(token="your_token")
result = client.upload_and_extract(
    file_path="input/document.pdf",
    output_dir="output",
    model_version="pipeline",
    language="en",
    wait_completion=True,
    poll_interval=10
)
```

### BatchConverter

```python
from src.converter import BatchConverter

converter = BatchConverter(client)
results = converter.convert_all()
# Returns: {success: int, skipped: int, failed: int}
```

## License

This project uses the MinerU API. See https://mineru.net for terms of service.
