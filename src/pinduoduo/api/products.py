"""DDK catalog and authorized merchant item details."""

import re
from collections.abc import Sequence
from decimal import Decimal
from typing import Any

from pinduoduo.api import (
    Object,
    OfficialGroup,
    identifier,
    records,
    required_text,
    unsupported,
    yuan,
)
from pinduoduo.exceptions import ProductNotFoundError, ResponseFormatError
from pinduoduo.models import (
    SKU,
    Coupon,
    Price,
    Product,
    ProductDetails,
    ProductVariant,
    Review,
    Shipping,
)


def _images(*values: Any) -> list[str]:
    images: list[str] = []
    for value in values:
        for url in value if isinstance(value, list) else [value]:
            if isinstance(url, str) and url and url not in images:
                images.append(url)
    return images


def affiliate_product(row: Object, search_id: str | None = None) -> Product:
    sales = str(row.get("sales_tip", ""))
    return Product(
        id=required_text(row, "goods_sign"),
        title=required_text(row, "goods_name"),
        brand=row.get("brand_name") or None,
        description=row.get("goods_desc") or None,
        min_price=yuan(row.get("min_group_price")),
        shop_id=identifier(row.get("mall_id")),
        shop_name=row.get("mall_name"),
        category_id=identifier(row.get("cat_id")),
        images=_images(
            row.get("goods_image_url"),
            row.get("goods_gallery_urls"),
            row.get("goods_thumbnail_url"),
        ),
        source="pdd.ddk",
        sales_count=int(sales) if re.fullmatch("[0-9]+", sales) else None,
        search_id=search_id,
        raw_data=row,
    )


def _sku(row: Object, *, seller: bool) -> SKU:
    sku_id = required_text(row, "sku_id" if seller else "sku_id_code")
    fields = (
        ("spec", "parent_name", "spec_name")
        if seller
        else ("spec_list", "parent_spec_value", "spec_value")
    )
    specs = (
        {required_text(v, fields[1]): required_text(v, fields[2]) for v in records(row, fields[0])}
        if row.get(fields[0]) is not None
        else {}
    )
    return SKU(
        id=sku_id,
        specs=specs,
        raw_data=row,
        on_sale=row.get("is_onsale"),
        stock=row.get("quantity") if seller else None,
        image=row.get("thumb_url" if seller else "sku_thumb_url"),
        prices=Price(
            sku_id=sku_id,
            group=yuan(row.get("multi_price" if seller else "min_group_price")),
            normal=yuan(row.get("price")) if seller else None,
            affiliate_estimate=yuan(row.get("jinbao_goods_price")) if not seller else None,
            raw_data=row,
        ),
    )


def _coupons(row: Object) -> list[Coupon] | None:
    if row.get("has_coupon") is False:
        return []
    fields = [k for k in row if k.startswith("coupon_")]
    if not fields and row.get("has_coupon") is not True:
        return None
    return [
        Coupon(
            kind="product",
            amount=yuan(row.get("coupon_discount")),
            minimum_spend=yuan(row.get("coupon_min_order_amount")),
            starts_at=row.get("coupon_start_time"),
            ends_at=row.get("coupon_end_time"),
            remaining=row.get("coupon_remain_quantity"),
            raw_data={k: row[k] for k in fields},
        )
    ]


class ProductAPI(OfficialGroup):
    async def get_product_details(
        self, product_id: str, *, need_sku_info: bool = False
    ) -> ProductDetails:
        params = {**self._affiliate_params(), "goods_sign": product_id}
        if need_sku_info:
            params["need_sku_info"] = True
        body = await self._body("pdd.ddk.goods.detail", params)
        matches = records(body, "goods_details")
        if not matches:
            raise ProductNotFoundError("No affiliate listing returned for this goods_sign")
        row = matches[0]
        product = affiliate_product(row)
        if product.id != product_id:
            raise ResponseFormatError("DDK detail goods_sign differs from requested listing")
        prices = Price(
            min_group=product.min_price,
            min_normal=yuan(row.get("min_normal_price")),
            raw_data={k: row[k] for k in ("min_group_price", "min_normal_price") if k in row},
        )
        skus = (
            [_sku(s, seller=False) for s in records(row, "sku_list")]
            if row.get("sku_list") is not None
            else None
        )
        return ProductDetails(
            **product.model_dump(), prices=prices, skus=skus, coupons=_coupons(row)
        )

    async def get_product(self, product_id: str) -> ProductDetails:
        return await self.get_product_details(product_id)

    async def get_seller_product(self, goods_id: int | str) -> ProductDetails:
        row = await self._body("pdd.goods.detail.get", {"goods_id": int(goods_id)})
        skus = (
            [_sku(s, seller=True) for s in records(row, "sku_list")]
            if row.get("sku_list") is not None
            else None
        )
        shipping = None
        if "shipment_limit_second" in row or "cost_template_id" in row:
            shipping = Shipping(
                dispatch_limit_seconds=row.get("shipment_limit_second"),
                cost_template_id=identifier(row.get("cost_template_id")),
                raw_data={
                    k: row[k] for k in ("shipment_limit_second", "cost_template_id") if k in row
                },
            )
        return ProductDetails(
            id=required_text(row, "goods_id"),
            title=required_text(row, "goods_name"),
            description=row.get("goods_desc"),
            category_id=identifier(row.get("cat_id")),
            images=_images(
                row.get("image_url"),
                row.get("carousel_gallery_list"),
                row.get("detail_gallery_list"),
            ),
            skus=skus,
            shipping=shipping,
            raw_data=row,
            source="pdd.seller",
        )

    async def get_product_images(self, product_id: str) -> list[str]:
        return (await self.get_product(product_id)).images

    async def get_product_description(self, product_id: str) -> str | None:
        return (await self.get_product(product_id)).description

    async def get_product_skus(self, product_id: str, *, seller: bool = False) -> list[SKU]:
        product = (
            await self.get_seller_product(product_id)
            if seller
            else await self.get_product_details(product_id, need_sku_info=True)
        )
        if product.skus is None:
            raise unsupported(
                "get_product_skus", "SKU data was omitted; check DDK SKU or seller grant"
            )
        return product.skus

    async def get_product_variants(
        self, product_id: str, *, seller: bool = False
    ) -> list[ProductVariant]:
        return [
            ProductVariant(id=s.id, specs=s.specs, image=s.image, raw_data=s.raw_data)
            for s in await self.get_product_skus(product_id, seller=seller)
        ]

    async def get_product_specs(self, product_id: str, *, seller: bool = False) -> list[Object]:
        if seller:
            row = (await self.get_seller_product(product_id)).raw_data
            if row.get("goods_property_list") is None:
                raise unsupported("get_product_specs", "merchant product properties absent")
            return records(row, "goods_property_list")
        return [{"sku_id": s.id, "specs": s.specs} for s in await self.get_product_skus(product_id)]

    async def get_product_price(
        self, product_id: str, *, sku_id: str | None = None, seller: bool = False
    ) -> Price:
        if sku_id is None and not seller:
            result = (await self.get_product_details(product_id)).prices
            if result is None:
                raise unsupported("get_product_price", "DDK prices were omitted")
            return result
        if sku_id is None:
            raise ValueError("Select a merchant sku_id to quote its price")
        for sku in await self.get_product_skus(product_id, seller=seller):
            if sku.id == sku_id and sku.prices is not None:
                return sku.prices
        raise ProductNotFoundError("No matching SKU for this listing")

    async def get_product_stock(
        self, product_id: str, *, seller: bool = False
    ) -> dict[str, int | None]:
        if not seller:
            raise unsupported(
                "get_product_stock", "stock quantities require the seller goods_id and seller=True"
            )
        return {s.id: s.stock for s in await self.get_product_skus(product_id, seller=True)}

    async def get_product_reviews(self, product_id: str) -> list[Review]:
        raise unsupported("get_product_reviews", "no verified catalog review feed")

    async def get_product_sales(self, product_id: str) -> int | None:
        return (await self.get_product(product_id)).sales_count

    async def get_product_shipping(
        self, product_id: str, *, seller: bool = False
    ) -> Shipping | None:
        if not seller:
            raise unsupported(
                "get_product_shipping", "dispatch details require an authorized seller goods_id"
            )
        return (await self.get_seller_product(product_id)).shipping

    async def get_product_coupons(self, product_id: str) -> list[Coupon] | None:
        return (await self.get_product_details(product_id)).coupons

    async def get_product_discounts(self, product_id: str) -> Object:
        row = (await self.get_product_details(product_id)).raw_data
        return {
            k: v
            for k, v in row.items()
            if k.startswith(("coupon_", "extra_coupon_", "mall_coupon_", "clt_cpn_"))
        }

    async def get_product_url(self, product_id: str) -> str:
        raise unsupported(
            "get_product_url",
            "DDK details expose no canonical URL; generate an affiliate link with a PID",
        )

    async def get_products_batch(self, product_ids: Sequence[str]) -> list[ProductDetails]:
        if isinstance(product_ids, str):
            raise TypeError("Pass a sequence of goods_sign values")
        items = {key: await self.get_product_details(key) for key in dict.fromkeys(product_ids)}
        return [items[key] for key in product_ids]

    async def get_commission(self, product_id: str) -> Decimal | None:
        rate = (await self.get_product(product_id)).raw_data.get("promotion_rate")
        return None if rate is None else Decimal(str(rate)).scaleb(-3)
