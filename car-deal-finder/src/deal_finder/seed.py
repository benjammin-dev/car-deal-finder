"""Load listings from a CSV file.

Usage:  python -m deal_finder.seed data/seed_listings.csv
Safe to run repeatedly: existing listings are updated, not duplicated.
"""

import csv
import sys
from pathlib import Path

from .db import SessionLocal, init_db
from .ingest import upsert_listing
from .schemas import ListingCreate


def load_csv(path: Path) -> list[ListingCreate]:
    with path.open(newline="", encoding="utf-8") as f:
        rows = csv.DictReader(f)
        # Blank cells become None so optional fields validate cleanly.
        return [ListingCreate(**{k: (v or None) for k, v in row.items()}) for row in rows]


def main(path: str) -> None:
    init_db()
    listings = load_csv(Path(path))
    created = updated = 0
    with SessionLocal() as session:
        for data in listings:
            result = upsert_listing(session, data)
            created += result.created
            updated += not result.created
        session.commit()
    print(f"Seeded {created} new and {updated} existing listings from {path}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "data/seed_listings.csv")
