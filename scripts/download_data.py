"""Download only explicitly permitted US government publications."""
import hashlib
import json
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compliance.config import ROOT  # noqa: E402


def main():
    raw = ROOT / "data" / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    manifest = []
    sources = json.loads((ROOT / "data" / "sources.json").read_text(encoding="utf-8"))
    for source in sources:
        path = raw / f"{source['id']}.pdf"
        if not path.exists():
            response = requests.get(source["url"], timeout=60)
            response.raise_for_status()
            if not response.content.startswith(b"%PDF"):
                raise ValueError(f"Not a PDF: {source['id']}")
            path.write_bytes(response.content)
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        manifest.append({**source, "sha256": digest})
        print(f"Ready: {source['id']}")
    (raw / "manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
