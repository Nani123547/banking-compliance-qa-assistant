from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "data" / "index"
DEFAULT_MODEL = "openai/gpt-oss-20b"
THRESHOLD = 0.10
MIN_COVERAGE = 0.55
REFUSAL = "Not found in the documents."
DISCLAIMER = (
    "Informational only. Not legal or compliance advice. "
    "Always check the official source documents."
)
