# app/schemas/item.py
from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from enum import Enum
from typing import Annotated
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, StringConstraints, field_validator, model_validator
from pydantic.types import NonNegativeInt, PositiveInt

SkuStr = Annotated[str, StringConstraints(min_length=3, max_length=32, pattern=r"^[A-Z0-9_-]+$")]
TagStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)]
NameStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=80)]
Price = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]  # ← 替代 condecimal


class Currency(str, Enum):
    CNY = "CNY"
    USD = "USD"
    EUR = "EUR"
    JPY = "JPY"


class ItemCreate(BaseModel):
    sku: SkuStr
    name: NameStr
    price: Price  # ← 用别名
    currency: Currency = Currency.CNY
    quantity: PositiveInt
    tags: list[TagStr] | None = None

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, v: list[str] | None) -> list[str] | None:
        if v is None:
            return v
        deduped = list(dict.fromkeys(v))
        if len(deduped) > 10:
            raise ValueError("最多 10 个标签")
        return deduped


class Item(ItemCreate):
    id: UUID = Field(default_factory=uuid4)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    deleted: bool = False

    @model_validator(mode="after")
    def check_currency_rules(self) -> Item:
        if self.currency == Currency.JPY and (self.price % 1) != 0:
            raise ValueError("JPY 价格必须为整数")
        return self


class ItemOut(BaseModel):
    id: UUID
    sku: SkuStr
    name: NameStr
    price: Price  # ← 用别名
    currency: Currency
    quantity: NonNegativeInt
    tags: list[TagStr] | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
