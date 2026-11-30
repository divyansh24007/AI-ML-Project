from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.db.dataset_loader import ensure_dataset  # noqa: E402


def main() -> int:
    refresh = "--refresh" in sys.argv[1:]
    folder = ensure_dataset(refresh=refresh)
    print(f"MovieLens dataset is ready: {folder}")
    for name in ("ratings.csv", "movies.csv", "links.csv", "tags.csv"):
        path = folder / name
        if path.exists():
            print(f"  {name}: {path.stat().st_size:,} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
