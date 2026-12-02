from datetime import datetime

from sqlalchemy import JSON, ForeignKey, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class Listing(Base):
    """One car listing from one source."""

    __tablename__ = "listings"
    __table_args__ = (UniqueConstraint("source", "source_id", name="uq_source_listing"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(50))
    source_id: Mapped[str] = mapped_column(String(100))
    vin: Mapped[str | None] = mapped_column(String(17), index=True)
    year: Mapped[int]
    make: Mapped[str] = mapped_column(String(50))
    model: Mapped[str] = mapped_column(String(50))
    trim: Mapped[str | None] = mapped_column(String(100))
    mileage: Mapped[int | None]
    price: Mapped[int]  # whole US dollars
    zip_code: Mapped[str | None] = mapped_column(String(10))
    seller_type: Mapped[str | None] = mapped_column(String(20))  # "dealer" or "private"
    url: Mapped[str | None] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    first_seen: Mapped[datetime] = mapped_column(server_default=func.now())
    last_seen: Mapped[datetime] = mapped_column(server_default=func.now())

    price_history: Mapped[list["PriceHistory"]] = relationship(
        back_populates="listing", cascade="all, delete-orphan", order_by="PriceHistory.id"
    )
    analysis: Mapped["ListingAnalysis | None"] = relationship(
        back_populates="listing", cascade="all, delete-orphan"
    )


class PriceHistory(Base):
    """Every price we've observed for a listing, so we can spot price drops."""

    __tablename__ = "price_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    listing_id: Mapped[int] = mapped_column(ForeignKey("listings.id", ondelete="CASCADE"))
    price: Mapped[int]
    observed_at: Mapped[datetime] = mapped_column(server_default=func.now())

    listing: Mapped[Listing] = relationship(back_populates="price_history")


class ListingAnalysis(Base):
    """AI-extracted facts about a listing (filled in Milestone 3).

    model_name and prompt_version are stored so eval results can be traced
    back to exactly which model + prompt produced them.
    """

    __tablename__ = "listing_analysis"

    listing_id: Mapped[int] = mapped_column(
        ForeignKey("listings.id", ondelete="CASCADE"), primary_key=True
    )
    title_status: Mapped[str | None] = mapped_column(String(30))  # clean, salvage, rebuilt...
    accident_mentioned: Mapped[bool | None]
    red_flags: Mapped[list[str]] = mapped_column(JSON, default=list)
    summary: Mapped[str | None] = mapped_column(Text)
    model_name: Mapped[str] = mapped_column(String(100))
    prompt_version: Mapped[str] = mapped_column(String(20))
    analyzed_at: Mapped[datetime] = mapped_column(server_default=func.now())

    listing: Mapped[Listing] = relationship(back_populates="analysis")
