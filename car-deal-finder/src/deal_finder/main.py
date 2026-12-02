from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .db import get_session
from .ingest import upsert_listing
from .models import Listing
from .schemas import ListingCreate, ListingDetail, ListingRead

SessionDep = Annotated[Session, Depends(get_session)]

app = FastAPI(title="Car Deal Finder", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/listings", response_model=list[ListingRead])
def list_listings(
    session: SessionDep,
    make: str | None = None,
    model: str | None = None,
    max_price: int | None = Query(default=None, ge=0),
    max_mileage: int | None = Query(default=None, ge=0),
    min_year: int | None = None,
    limit: int = Query(default=50, ge=1, le=200),
) -> list[Listing]:
    stmt = select(Listing)
    if make:
        stmt = stmt.where(func.lower(Listing.make) == make.lower())
    if model:
        stmt = stmt.where(func.lower(Listing.model) == model.lower())
    if max_price is not None:
        stmt = stmt.where(Listing.price <= max_price)
    if max_mileage is not None:
        stmt = stmt.where(Listing.mileage <= max_mileage)
    if min_year is not None:
        stmt = stmt.where(Listing.year >= min_year)
    stmt = stmt.order_by(Listing.price).limit(limit)
    return list(session.scalars(stmt))


@app.get("/listings/{listing_id}", response_model=ListingDetail)
def get_listing(listing_id: int, session: SessionDep) -> Listing:
    listing = session.get(Listing, listing_id)
    if listing is None:
        raise HTTPException(status_code=404, detail="Listing not found")
    return listing


@app.post("/listings", response_model=ListingRead)
def create_or_update_listing(
    data: ListingCreate, session: SessionDep
) -> Listing:
    result = upsert_listing(session, data)
    session.commit()
    return result.listing
