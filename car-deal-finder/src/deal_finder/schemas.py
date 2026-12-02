from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ListingCreate(BaseModel):
    source: str = Field(min_length=1, max_length=50)
    source_id: str = Field(min_length=1, max_length=100)
    vin: str | None = Field(default=None, max_length=17)
    year: int = Field(ge=1980, le=2030)
    make: str = Field(min_length=1, max_length=50)
    model: str = Field(min_length=1, max_length=50)
    trim: str | None = None
    mileage: int | None = Field(default=None, ge=0)
    price: int = Field(gt=0)
    zip_code: str | None = None
    seller_type: Literal["dealer", "private"] | None = None
    url: str | None = None
    description: str | None = None


class PriceHistoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    price: int
    observed_at: datetime


class ListingRead(ListingCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_seen: datetime
    last_seen: datetime


class ListingDetail(ListingRead):
    price_history: list[PriceHistoryRead] = []
