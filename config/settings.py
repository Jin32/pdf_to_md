"""Configuration settings for PDF to Markdown converter."""

# API Configuration
API_BASE_URL = "https://mineru.net/api/v4"
MODEL_VERSION = "pipeline"  # or "vlm"
LANGUAGE = "en"             # or "ch"

# Processing Configuration
POLL_INTERVAL = 10          # seconds between status checks
WAIT_COMPLETION = True      # wait for batch to complete
DELAY_BETWEEN_CONVERSIONS = 2  # seconds between API calls

# Directory Configuration (relative to project root)
INPUT_DIR = "input"
OUTPUT_DIR = "output"
LOG_DIR = "logs"
