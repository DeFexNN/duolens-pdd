"""Provider-neutral data models. Prices are major currency units."""

from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, Field


class Record(BaseModel):
    raw_data: dict[str, Any] = Field(default_factory=dict)


class Price(Record):
    currency: str = "CNY"
    sku_id: str | None = None
    min_group: Decimal | None = None
    min_normal: Decimal | None = None
    group: Decimal | None = None
    normal: Decimal | None = None
    after_coupon: Decimal | None = None
    affiliate_estimate: Decimal | None = None


class ProductVariant(Record):
    id: str
    specs: dict[str, str] = Field(default_factory=dict)
    image: str | None = None


class SKU(ProductVariant):
    prices: Price | None = None
    stock: int | None = None
    on_sale: bool | None = None


class Coupon(Record):
    kind: str
    amount: Decimal | None = None
    minimum_spend: Decimal | None = None
    starts_at: int | None = None
    ends_at: int | None = None
    remaining: int | None = None
    currency: str = "CNY"


class Shipping(Record):
    dispatch_limit_seconds: int | None = None
    cost_template_id: str | None = None


class Product(Record):
    id: str
    title: str
    description: str | None = None
    brand: str | None = None
    model: str | None = None
    price: Decimal | None = None
    min_price: Decimal | None = None
    max_price: Decimal | None = None
    currency: str = "CNY"
    images: list[str] = Field(default_factory=list)
    url: str | None = None
    shop_id: str | None = None
    shop_name: str | None = None
    sales_count: int | None = None
    rating: float | None = None
    category_id: str | None = None
    similarity_score: float | None = None
    source: str
    search_id: str | None = None


class ProductDetails(Product):
    prices: Price | None = None
    skus: list[SKU] | None = None
    specs: dict[str, str] | None = None
    coupons: list[Coupon] | None = None
    shipping: Shipping | None = None


class Shop(Record):
    id: str
    name: str
    description: str | None = None
    logo: str | None = None
    rating: float | None = None


class Category(Record):
    id: str
    name: str
    parent_id: str | None = None
    level: int | None = None
    children: list["Category"] | None = None


class Review(Record):
    text: str | None = None
    rating: float | None = None


class Order(Record):
    id: str
    amount: Decimal | None = None
    status: int | None = None
    currency: str = "CNY"
    source: str


class SearchResult(Record):
    items: list[Product]
    source: str
    total: int | None = None
    list_id: str | None = None
    search_id: str | None = None


class ImageSearchResult(SearchResult):
    scope: Literal["global", "local"] = "global"
