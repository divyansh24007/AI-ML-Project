"""Thin compatibility entrypoint delegating dataset download to scripts/download_dataset.py."""
from __future__ import annotations

from scripts.download_dataset import main

if __name__ == "__main__":
    raise SystemExit(main())
