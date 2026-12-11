"""Paged product discovery in the affiliate catalog."""

import unicodedata
from decimal import Decimal
from typing import Any
from urllib.parse import urlsplit

from pinduoduo.api import Object, pagination, records, unsupported
from pinduoduo.api.products import ProductAPI, affiliate_product
from pinduoduo.exceptions import ProductNotFoundError, ResponseFormatError
from pinduoduo.models import Product

_SORT = {
    "relevance": 0,
    "price_asc": 3,
    "price_desc": 4,
    "sales_asc": 5,
    "sales_desc": 6,
    "coupon_price_asc": 9,
    "coupon_price_desc": 10,
}


def _normal(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def _bounds(ranges: list[Object], filters: Object, field: str, range_id: int, scale: int) -> None:
    item: Object = {"range_id": range_id}
    for prefix, bound in (("min", "range_from"), ("max", "range_to")):
        raw = filters.pop(f"{prefix}_{field}", None)
        if raw is not None:
            number = Decimal(str(raw)) * scale
            if not number.is_finite() or number < 0 or number != number.to_integral_value():
                raise ValueError(f"Invalid {field} bound")
            item[bound] = int(number)
    if item.get("range_to", item.get("range_from", 0)) < item.get("range_from", 0):
        raise ValueError(f"Minimum {field} exceeds maximum")
    if len(item) > 1:
        ranges.append(item)


class SearchAPI(ProductAPI):
    async def _search(
        self, base: Object, limit: int, page_size: int, max_pages: int, filters: Object
    ) -> list[Product]:
        pagination(limit, page_size)
        if max_pages < 1:
            raise ValueError("max_pages must be positive")
        params = {**self._affiliate_params(), **base}
        brand = filters.pop("brand", None)
        seller_id = filters.pop("seller_id", None)
        category = filters.pop("category_id", None)
        if category is not None:
            params["cat_id"] = int(category)
        if "sort" in filters:
            sort = filters.pop("sort")
            if sort not in _SORT:
                raise ValueError(f"sort must be one of {', '.join(_SORT)}")
            params["sort_type"] = _SORT[sort]
        if "with_coupon" in filters:
            params["with_coupon"] = filters.pop("with_coupon")
        ranges: list[Object] = []
        _bounds(ranges, filters, "price", 0, 100)
        _bounds(ranges, filters, "sales", 5, 1)
        _bounds(ranges, filters, "rating", 13, 1)
        if ranges:
            params["range_list"] = ranges
        if filters:
            raise unsupported("search filters", f"no affiliate mapping for {', '.join(filters)}")
        if not limit:
            return []
        size = page_size if brand or seller_id is not None else min(limit, page_size)
        params["page_size"] = size
        output: list[Product] = []
        seen: set[str] = set()
        for page in range(1, max_pages + 1):
            body = await self._body("pdd.ddk.goods.search", {**params, "page": page})
            rows = records(body, "goods_list")
            before = len(seen)
            for row in rows:
                p = affiliate_product(row, body.get("search_id"))
                if p.id in seen:
                    continue
                seen.add(p.id)
                if brand is not None and (not p.brand or _normal(p.brand) != _normal(brand)):
                    continue
                if seller_id is not None and p.shop_id != str(seller_id):
                    continue
                output.append(p)
                if len(output) == limit:
                    return output
            if (
                len(rows) < size
                or len(seen) == before
                or (body.get("total_count") is not None and page * size >= body["total_count"])
            ):
                break
            if body.get("list_id"):
                params["list_id"] = body["list_id"]
            else:
                params.pop("list_id", None)
        return output

    async def search_by_text(
        self,
        /,
        query: str,
        *,
        limit: int = 20,
        page_size: int = 50,
        max_pages: int = 100,
        **filters: Any,
    ) -> list[Product]:
        if not query.strip():
            raise ValueError("query cannot be empty")
        return await self._search({"keyword": query}, limit, page_size, max_pages, filters)

    async def search_by_model(
        self, model: str, *, limit: int = 20, candidate_limit: int = 50
    ) -> list[Product]:
        """Verify the model dimension against SKU specifications among bounded keyword candidates."""
        if limit < 0 or candidate_limit < 1:
            raise ValueError("limit must be nonnegative and candidate_limit must be positive")
        if not limit:
            return []
        matches: list[Product] = []
        for product in await self.search_by_text(model, limit=candidate_limit):
            skus = await self.get_product_skus(product.id)
            if any(
                _normal(name) in {"型号", "产品型号", "商品型号", "model", "model number"}
                and _normal(value) == _normal(model)
                for sku in skus
                for name, value in sku.specs.items()
            ):
                matches.append(product.model_copy(update={"model": model}))
            if len(matches) == limit:
                break
        return matches

    async def search_by_brand(self, /, brand: str, **filters: Any) -> list[Product]:
        return await self.search_by_text(brand, brand=brand, **filters)

    async def search_by_category(
        self,
        /,
        category_id: int | str,
        *,
        limit: int = 20,
        page_size: int = 50,
        max_pages: int = 100,
        **filters: Any,
    ) -> list[Product]:
        return await self._search(
            {"cat_id": int(category_id)}, limit, page_size, max_pages, filters
        )

    async def search_by_barcode(self, barcode: str) -> list[Product]:
        raise unsupported("search_by_barcode", "no verified affiliate barcode index")

    async def search_by_url(self, url: str) -> Product:
        parsed = urlsplit(url)
        host = (parsed.hostname or "").lower()
        if parsed.scheme not in {"https", "http"} or not any(
            host == domain or host.endswith("." + domain)
            for domain in ("yangkeduo.com", "pinduoduo.com")
        ):
            raise ValueError("Expected a Pinduoduo product or Jinbao promotion URL")
        result = await self.search_by_text(url, limit=2)
        if not result:
            raise ProductNotFoundError("URL did not resolve to an affiliate product")
        if len(result) > 1:
            raise ResponseFormatError("Ambiguous affiliate URL result")
        return result[0]

    async def _recommend(
        self, channel: int, limit: int, page_size: int, sign: str | None = None
    ) -> list[Product]:
        pagination(limit, page_size)
        if not limit:
            return []
        size = min(limit, page_size)
        params = {**self._affiliate_params(), "channel_type": channel, "limit": size}
        if sign is not None:
            params["goods_sign_list"] = [sign]
        seen: set[str] = set()
        result: list[Product] = []
        offset = 0
        while len(result) < limit:
            body = await self._body("pdd.ddk.goods.recommend.get", {**params, "offset": offset})
            rows = records(body, "list")
            before = len(seen)
            for row in rows:
                product = affiliate_product(row, body.get("search_id"))
                if product.id not in seen:
                    result.append(product)
                    seen.add(product.id)
                    if len(result) == limit:
                        return result
            offset += size
            if (
                len(rows) < size
                or len(seen) == before
                or (body.get("total") is not None and offset >= body["total"])
            ):
                break
            if not body.get("list_id"):
                raise ResponseFormatError("DDK omitted list_id needed to continue recommendations")
            params["list_id"] = body["list_id"]
        return result

    async def search_similar(
        self, product_id: str, *, limit: int = 20, page_size: int = 20
    ) -> list[Product]:
        return await self._recommend(3, limit, page_size, product_id)

    async def get_recommended_products(
        self, *, limit: int = 20, page_size: int = 20
    ) -> list[Product]:
        return await self._recommend(4, limit, page_size)

    async def get_trending_products(self, *, limit: int = 20, page_size: int = 20) -> list[Product]:
        return await self._recommend(5, limit, page_size)
