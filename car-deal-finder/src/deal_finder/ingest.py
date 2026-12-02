from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import Listing, PriceHistory
from .schemas import ListingCreate


@dataclass
class UpsertResult:
    listing: Listing
    created: bool
    price_changed: bool


def upsert_listing(session: Session, data: ListingCreate) -> UpsertResult:
    """Insert a new listing or update an existing one (matched on source + source_id).

    Records a price_history row when a listing is new or its price changed,
    so running the same import twice is safe.
    """
    listing = session.scalar(
        select(Listing).where(Listing.source == data.source, Listing.source_id == data.source_id)
    )

    if listing is None:
        listing = Listing(**data.model_dump())
        listing.price_history.append(PriceHistory(price=data.price))
        session.add(listing)
        session.flush()
        return UpsertResult(listing, created=True, price_changed=False)

    price_changed = listing.price != data.price
    for field, value in data.model_dump().items():
        setattr(listing, field, value)
    listing.last_seen = func.now()
    if price_changed:
        listing.price_history.append(PriceHistory(price=data.price))
    session.flush()
    return UpsertResult(listing, created=False, price_changed=price_changed)
