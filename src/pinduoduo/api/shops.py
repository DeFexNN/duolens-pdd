"""Shop APIs for the merchant that granted the access token."""

from pinduoduo.api import OfficialGroup, pagination, records, required_text, unsupported
from pinduoduo.models import Product, Review, Shop


class ShopAPI(OfficialGroup):
    async def get_shop(self, shop_id: str) -> Shop:
        row = await self._body("pdd.mall.info.get", {})
        actual = required_text(row, "mall_id")
        if actual != str(shop_id):
            raise unsupported("get_shop", "seller token belongs to a different shop")
        return Shop(
            id=actual,
            name=required_text(row, "mall_name"),
            description=row.get("mall_desc"),
            logo=row.get("logo"),
            raw_data=row,
        )

    async def get_shop_details(self, shop_id: str) -> Shop:
        return await self.get_shop(shop_id)

    async def get_shop_products(
        self, shop_id: str, *, limit: int = 20, page_size: int = 50
    ) -> list[Product]:
        pagination(limit, page_size)
        if not limit:
            return []
        shop = await self.get_shop(shop_id)
        size = min(limit, page_size)
        output: list[Product] = []
        seen: set[str] = set()
        page = 1
        while len(output) < limit:
            body = await self._body("pdd.goods.list.get", {"page": page, "page_size": size})
            rows = records(body, "goods_list")
            before = len(seen)
            for row in rows:
                product_id = required_text(row, "goods_id")
                if product_id in seen:
                    continue
                seen.add(product_id)
                image = row.get("image_url") or row.get("thumb_url")
                output.append(
                    Product(
                        id=product_id,
                        title=required_text(row, "goods_name"),
                        images=[image] if image else [],
                        source="pdd.seller",
                        shop_id=shop.id,
                        shop_name=shop.name,
                        raw_data=row,
                    )
                )
                if len(output) == limit:
                    break
            if (
                len(rows) < size
                or len(seen) == before
                or (body.get("total_count") is not None and page * size >= body["total_count"])
            ):
                break
            page += 1
        return output

    async def get_shop_rating(self, shop_id: str) -> float | None:
        raise unsupported(
            "get_shop_rating", "no numeric overall rating in the verified shop response"
        )

    async def get_shop_reviews(self, shop_id: str) -> list[Review]:
        raise unsupported("get_shop_reviews", "no verified shop review feed")

    async def search_shops(self, query: str) -> list[Shop]:
        raise unsupported(
            "search_shops", "no documented marketplace-wide shop search in the catalog"
        )
