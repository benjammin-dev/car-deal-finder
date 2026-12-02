from pathlib import Path

from deal_finder.ingest import upsert_listing
from deal_finder.schemas import ListingCreate
from deal_finder.seed import load_csv


def test_upsert_is_idempotent(session, listing_payload):
    data = ListingCreate(**listing_payload)
    first = upsert_listing(session, data)
    second = upsert_listing(session, data)

    assert first.created and not second.created
    assert not second.price_changed
    assert first.listing.id == second.listing.id
    assert len(second.listing.price_history) == 1


def test_price_drop_is_recorded(session, listing_payload):
    upsert_listing(session, ListingCreate(**listing_payload))
    result = upsert_listing(session, ListingCreate(**{**listing_payload, "price": 16000}))

    assert result.price_changed
    assert [p.price for p in result.listing.price_history] == [17000, 16000]


def test_seed_csv_parses():
    path = Path(__file__).parent.parent / "data" / "seed_listings.csv"
    listings = load_csv(path)
    assert len(listings) == 8
    assert all(item.price > 0 for item in listings)
