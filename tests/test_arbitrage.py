from datetime import date
from decimal import Decimal

import httpx

from pinduoduo.models import Product
from pinduoduo.utils.arbitrage import (
    analyze_electronics,
    compare_specs,
    deduplicate,
    normalize_title,
    translate_title,
)
from pinduoduo.utils.currency import NBUCurrencyProvider, cny_to_uah


def test_listing_clues_preserve_uncertainty():
    clues = analyze_electronics("苹果 iPhone 15 Pro Max 手机壳 高仿 盒装")
    assert clues.accessory_mentions == ("手机壳",)
    assert clues.replica_mentions == ("高仿",)
    assert (clues.brand, clues.model, clues.package) == ("Apple", "iphone 15 pro max", "boxed")
    assert analyze_electronics("USB").condition is None
    assert normalize_title(" ＲＴＸ  4060 ") == "rtx 4060"


def test_specs_and_dedup():
    assert compare_specs({"ram": "8 GB"}, {}) == {"ram": ("8 GB", None)}
    p = Product(id="1", title="card", source="supplier")
    other = p.model_copy(update={"source": "affiliate"})
    assert deduplicate([p, other, p]) == [p, other]


async def test_dated_currency_and_translation():
    def rate(req):
        assert req.url.params["start"] == "20251201"
        return httpx.Response(
            200, json=[{"cc": "CNY", "exchangedate": "01.12.2025", "rate_per_unit": 5.91234}]
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(rate)) as http:
        assert await cny_to_uah(
            Decimal(10), date(2025, 12, 1), NBUCurrencyProvider(http)
        ) == Decimal("59.12")

    class Translator:
        async def translate(self, text, *, source, target):
            assert (source, target) == ("zh", "uk")
            return {"鼠标": "миша"}[text]

    assert await translate_title("鼠标", Translator()) == "миша"
