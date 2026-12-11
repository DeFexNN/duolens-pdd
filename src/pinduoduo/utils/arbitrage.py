"""Opt-in listing analysis. Labels describe clues in the supplied text."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Protocol

from ..models import Product


def normalize_title(title: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", title).casefold().split())


_BRANDS = {
    "Apple": ("apple", "苹果", "iphone", "macbook", "ipad"),
    "NVIDIA": ("nvidia", "英伟达", "geforce"),
    "AMD": ("amd", "锐龙", "ryzen", "radeon"),
    "Intel": ("intel", "英特尔"),
    "Samsung": ("samsung", "三星"),
    "Xiaomi": ("xiaomi", "小米", "redmi"),
    "Huawei": ("huawei", "华为"),
    "Lenovo": ("lenovo", "联想"),
    "ASUS": ("asus", "华硕"),
    "Sony": ("sony", "索尼"),
    "Logitech": ("logitech", "罗技"),
}
_MODEL = re.compile(
    r"iphone\s*\d{1,2}(?:\s*(?:pro\s*max|pro|plus|mini|air))?"
    r"|(?:rtx|gtx)\s*\d{4}(?:\s*ti)?(?:\s*super)?"
    r"|ryzen\s*[3579]\s*\d{4}[a-z0-9]*|i[3579]-\d{4,5}[a-z]*"
    r"|galaxy\s*s\d{2}(?:\s*(?:ultra|plus|\+))?",
    re.IGNORECASE,
)
_ACCESSORIES = (
    "保护壳",
    "手机壳",
    "保护套",
    "保护膜",
    "钢化膜",
    "散热支架",
    "空盒",
    "phone case",
    "screen protector",
    "box only",
)
_REPLICAS = ("高仿", "仿制", "山寨", "复刻", "replica", "clone")


@dataclass(frozen=True)
class ListingClues:
    brand: str | None
    model: str | None
    condition: str | None
    package: str | None
    accessory_mentions: tuple[str, ...]
    replica_mentions: tuple[str, ...]


def analyze_electronics(title: str) -> ListingClues:
    text = normalize_title(title)
    brands = [b for b, aliases in _BRANDS.items() if any(a in text for a in aliases)]
    model = _MODEL.search(text)
    condition = next(
        (
            label
            for pattern, label in (
                (r"翻新|refurbished", "refurbished"),
                (r"二手|used", "used"),
                (r"全新|brand new", "new"),
            )
            if re.search(pattern, text)
        ),
        None,
    )
    package = next(
        (
            label
            for pattern, label in (
                (r"空盒|box only", "box only"),
                (r"裸机|device only", "device only"),
                (r"套装|bundle", "bundle"),
                (r"盒装|boxed", "boxed"),
            )
            if re.search(pattern, text)
        ),
        None,
    )
    return ListingClues(
        brands[0] if len(brands) == 1 else None,
        model.group() if model else None,
        condition,
        package,
        tuple(x for x in _ACCESSORIES if x in text),
        tuple(x for x in _REPLICAS if x in text),
    )


def compare_specs(
    left: Mapping[str, str], right: Mapping[str, str]
) -> dict[str, tuple[str | None, str | None]]:
    """Return differences, including fields available from just one listing."""
    return {
        key: (left.get(key), right.get(key))
        for key in sorted(left.keys() | right.keys())
        if left.get(key) != right.get(key)
    }


def deduplicate(products: Iterable[Product]) -> list[Product]:
    result: dict[tuple[str, str], Product] = {}
    for product in products:
        result.setdefault((product.source, product.id), product)
    return list(result.values())


class TranslationProvider(Protocol):
    async def translate(self, text: str, *, source: str, target: str) -> str: ...


async def translate_title(title: str, provider: TranslationProvider, target: str = "uk") -> str:
    return await provider.translate(title, source="zh", target=target)
