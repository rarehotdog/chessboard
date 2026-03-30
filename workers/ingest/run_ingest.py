from __future__ import annotations

import argparse
import json

from app.services.ingestion import IngestService


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run CHESSBOARD canonical ingest jobs.")
    parser.add_argument("source", choices=["all", "fred", "eia", "yfinance", "sec"])
    parser.add_argument("--write", action="store_true", help="Persist rows to Supabase instead of dry-run mode.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = IngestService().run(args.source, dry_run=not args.write)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
