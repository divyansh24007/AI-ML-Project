"""Thin compatibility entrypoint delegating CLI tasks to scripts/train.py."""
from __future__ import annotations

from scripts.train import main

if __name__ == "__main__":
    raise SystemExit(main())
