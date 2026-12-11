"""Marketplace categories and merchant listing attributes."""

from pinduoduo.api import Object, OfficialGroup, identifier, records, required_text, unsupported
from pinduoduo.exceptions import ResponseFormatError
from pinduoduo.models import Category


class CategoryAPI(OfficialGroup):
    async def get_categories(self, parent_id: int | str = 0) -> list[Category]:
        body = await self._body("pdd.goods.cats.get", {"parent_cat_id": int(parent_id)})
        return [
            Category(
                id=required_text(row, "cat_id"),
                name=required_text(row, "cat_name"),
                parent_id=identifier(row.get("parent_cat_id")),
                level=row.get("level"),
                raw_data=row,
            )
            for row in records(body, "goods_cats_list")
        ]

    async def get_subcategories(self, category_id: int | str) -> list[Category]:
        return await self.get_categories(category_id)

    async def get_category_tree(
        self, parent_id: int | str = 0, *, depth: int = 4
    ) -> list[Category]:
        if not 1 <= depth <= 4:
            raise ValueError("Category depth must be between 1 and 4")

        async def visit(parent: str, remaining: int, ancestors: set[str]) -> list[Category]:
            children = await self.get_categories(parent)
            for child in children:
                if child.id in ancestors:
                    raise ResponseFormatError("A category repeats in its ancestry")
                if remaining > 1 and (child.level is None or child.level < 4):
                    child.children = await visit(child.id, remaining - 1, ancestors | {child.id})
            return children

        return await visit(str(parent_id), depth, {str(parent_id)})

    async def get_category_attributes(self, category_id: int | str) -> list[Object]:
        body = await self._body("pdd.goods.cat.rule.get", {"cat_id": int(category_id)})
        rule = body.get("goods_properties_rule")
        if not isinstance(rule, dict) or rule.get("properties") is None:
            raise unsupported(
                "get_category_attributes", "the leaf category returned no property rule"
            )
        return records(rule, "properties")

    async def get_brands(
        self, category_id: int | str, query: str = "", *, page: int = 1, page_size: int = 100
    ) -> list[Object]:
        if page < 1 or not 1 <= page_size <= 500:
            raise ValueError("page must be positive and page_size must be 1..500")
        attrs = await self.get_category_attributes(category_id)
        for attr in attrs:
            if str(attr.get("name", "")).strip().casefold() not in {"品牌", "brand"}:
                continue
            if not query:
                if attr.get("values") is None:
                    raise unsupported("get_brands", "no embedded values; supply a search term")
                values = records(attr, "values")
                return values[(page - 1) * page_size : page * page_size]
            if attr.get("ref_pid") is None:
                raise unsupported(
                    "get_brands", "brand reference property id absent from category rule"
                )
            body = await self._body(
                "pdd.goods.template.property.value.search",
                {
                    "cat_id": int(category_id),
                    "ref_pid": attr["ref_pid"],
                    "value": query,
                    "page_num": page,
                    "page_size": page_size,
                },
            )
            return records(body, "list")
        raise unsupported("get_brands", "the category has no recognized brand property")
