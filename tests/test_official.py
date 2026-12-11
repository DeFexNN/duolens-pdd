from datetime import date, datetime
from decimal import Decimal
from unittest.mock import AsyncMock, call

import pytest

from pinduoduo.exceptions import FeatureNotSupportedError, ProductNotFoundError, ResponseFormatError
from pinduoduo.providers.official import OfficialAPI


def goods(sign="sig", **fields):
    return {"goods_sign": sign, "goods_name": "Listing", **fields}


def detail(**fields):
    return {"goods_detail_response": {"goods_details": [goods(**fields)]}}


def search(*rows, **metadata):
    return {"goods_search_response": {"goods_list": list(rows), **metadata}}


async def test_filtered_pagination_uses_cursor_and_deduplicates():
    invoke = AsyncMock(
        side_effect=[
            search(goods("A", brand_name="X"), goods("B", brand_name="nvidia"), list_id="token"),
            search(
                goods("B", brand_name="nvidia"), goods("C", brand_name="NVIDIA"), list_id="next"
            ),
        ]
    )
    result = await OfficialAPI(invoke, "pid").search_by_brand(
        "NVIDIA",
        limit=2,
        page_size=2,
        min_price=Decimal("10.25"),
        max_price="20",
        min_sales=5,
        max_rating=4,
        category_id=3,
        sort="price_asc",
    )
    assert [p.id for p in result] == ["B", "C"]
    filters = {
        "keyword": "NVIDIA",
        "pid": "pid",
        "cat_id": 3,
        "sort_type": 3,
        "range_list": [
            {"range_id": 0, "range_from": 1025, "range_to": 2000},
            {"range_id": 5, "range_from": 5},
            {"range_id": 13, "range_to": 4},
        ],
        "page_size": 2,
    }
    assert invoke.await_args_list == [
        call("pdd.ddk.goods.search", {**filters, "page": 1}),
        call("pdd.ddk.goods.search", {**filters, "page": 2, "list_id": "token"}),
    ]


async def test_pagination_when_optional_list_id_is_absent():
    invoke = AsyncMock(side_effect=[search(goods("A")), search(goods("B"))])
    result = await OfficialAPI(invoke).search_by_text("keyboard", limit=2, page_size=1)
    assert [p.id for p in result] == ["A", "B"]
    assert invoke.await_args.args[1]["page"] == 2
    assert "list_id" not in invoke.await_args.args[1]


async def test_search_zero_stops_early_and_rejects_unsupported_filters():
    invoke = AsyncMock()
    api = OfficialAPI(invoke)
    assert await api.search_by_category(1, limit=0) == []
    with pytest.raises(FeatureNotSupportedError, match="in_stock"):
        await api.search_by_text("ssd", in_stock=True)
    with pytest.raises(ValueError):
        await api.search_by_text("ssd", min_price="10.005")
    invoke.assert_not_awaited()


@pytest.mark.parametrize(
    "method,args,channel",
    [
        ("get_trending_products", (), 5),
        ("get_recommended_products", (), 4),
        ("search_similar", ("seed",), 3),
    ],
)
async def test_recommendation_pagination(method, args, channel):
    invoke = AsyncMock(
        side_effect=[
            {"goods_basic_detail_response": {"list": [goods("a"), goods("b")], "list_id": "next"}},
            {"goods_basic_detail_response": {"list": [goods("c")], "search_id": "search-tag"}},
        ]
    )
    rows = await getattr(OfficialAPI(invoke), method)(*args, limit=3, page_size=2)
    assert rows[-1].search_id == "search-tag"
    assert rows[-1].similarity_score is None
    args2 = invoke.await_args_list[1].args[1]
    assert args2 == {
        "channel_type": channel,
        "limit": 2,
        "list_id": "next",
        "offset": 2,
        **({"goods_sign_list": ["seed"]} if channel == 3 else {}),
    }


async def test_prices_do_not_assign_accessory_minimum_to_listing():
    invoke = AsyncMock(
        return_value=detail(
            min_group_price=99,
            min_normal_price=199,
            coupon_discount=350,
            coupon_min_order_amount=9000,
            sales_tip="10万+",
            goods_gallery_urls=["a", "b"],
            goods_image_url="a",
            promotion_rate=125,
            sku_list=[
                {"sku_id_code": "cover", "min_group_price": 99, "is_onsale": 1, "spec_list": []},
                {
                    "sku_id_code": "device",
                    "min_group_price": 199950,
                    "jinbao_goods_price": 198895,
                    "spec_list": [{"parent_spec_value": "型号", "spec_value": "A790"}],
                },
            ],
        )
    )
    api = OfficialAPI(invoke)
    product = await api.get_product("sig")
    assert product.price is None and product.min_price == Decimal("0.99")
    assert product.prices.min_normal == Decimal("1.99")
    assert product.sales_count is None and product.raw_data["sales_tip"] == "10万+"
    assert product.images == ["a", "b"]
    assert product.coupons[0].minimum_spend == Decimal(90)
    assert product.coupons[0].amount == Decimal("3.5")
    price = await api.get_product_price("sig", sku_id="device")
    assert price.group == Decimal("1999.50") and price.after_coupon is None
    assert price.affiliate_estimate == Decimal("1988.95")
    assert await api.get_commission("sig") == Decimal("0.125")
    assert (
        call("pdd.ddk.goods.detail", {"goods_sign": "sig", "need_sku_info": True})
        in invoke.await_args_list
    )


async def test_seller_price_real_sku_stock_and_shipping():
    invoke = AsyncMock(
        return_value={
            "goods_detail_get_response": {
                "goods_id": 17,
                "goods_name": "board",
                "shipment_limit_second": 86400,
                "cost_template_id": 10,
                "sku_list": [{"sku_id": 3, "quantity": 0, "price": 12000, "multi_price": 11500}],
                "goods_property_list": [{"ref_pid": 12, "vvalue": "red"}],
            }
        }
    )
    api = OfficialAPI(invoke)
    assert await api.get_product_stock("17", seller=True) == {"3": 0}
    price = await api.get_product_price("17", sku_id="3", seller=True)
    assert price.group == Decimal(115) and price.normal == Decimal(120)
    assert (await api.get_product_shipping("17", seller=True)).dispatch_limit_seconds == 86400
    assert await api.get_product_specs("17", seller=True) == [{"ref_pid": 12, "vvalue": "red"}]
    with pytest.raises(ProductNotFoundError):
        await api.get_product_price("17", sku_id="missing", seller=True)


async def test_missing_sku_permissions_and_missing_products():
    api = OfficialAPI(AsyncMock(return_value=detail()))
    with pytest.raises(FeatureNotSupportedError, match="SKU"):
        await api.get_product_skus("sig")
    with pytest.raises(FeatureNotSupportedError):
        await api.get_product_stock("sig")
    with pytest.raises(ProductNotFoundError):
        await OfficialAPI(
            AsyncMock(return_value={"goods_detail_response": {"goods_details": []}})
        ).get_product("x")
    with pytest.raises(ResponseFormatError):
        await OfficialAPI(AsyncMock(return_value={"junk": {}})).get_product("sig")


async def test_model_validates_exact_dimension_only():
    invoke = AsyncMock(
        side_effect=[
            search(goods("sig"), goods("other")),
            detail(
                sku_list=[
                    {
                        "sku_id_code": "111",
                        "spec_list": [{"parent_spec_value": "型号", "spec_value": "RTX 4060"}],
                    }
                ]
            ),
            detail(
                sign="other",
                sku_list=[
                    {
                        "sku_id_code": "222",
                        "spec_list": [{"parent_spec_value": "型号", "spec_value": "RTX 4060 Ti"}],
                    }
                ],
            ),
        ]
    )
    rows = await OfficialAPI(invoke).search_by_model("rtx 4060")
    assert [(r.id, r.model) for r in rows] == [("sig", "rtx 4060")]


async def test_search_url_resolves_via_keyword_only():
    invoke = AsyncMock(return_value=search(goods()))
    api = OfficialAPI(invoke)
    url = "https://mobile.yangkeduo.com/goods.html?goods_id=12"
    assert (await api.search_by_url(url)).id == "sig"
    assert invoke.await_args.args[1]["keyword"] == url
    with pytest.raises(ValueError):
        await api.search_by_url("https://pinduoduo.com.example.org/goods")
    with pytest.raises(ProductNotFoundError):
        await OfficialAPI(AsyncMock(return_value=search())).search_by_url(url)


async def test_shop_products_are_scoped_to_merchant():
    mall = {"mall_info_get_response": {"mall_id": 4, "mall_name": "Seller A"}}
    api = OfficialAPI(
        AsyncMock(
            side_effect=[
                mall,
                {"goods_list_get_response": {"goods_list": [{"goods_id": 44, "goods_name": "X"}]}},
            ]
        )
    )
    rows = await api.get_shop_products("4")
    assert rows[0].source == "pdd.seller" and rows[0].shop_id == "4"
    bad = AsyncMock(return_value=mall)
    with pytest.raises(FeatureNotSupportedError):
        await OfficialAPI(bad).get_shop_products("3")
    assert bad.await_count == 1


async def test_categories_tree_and_leaf_brand_property():
    cats = AsyncMock(
        side_effect=[
            {
                "goods_cats_get_response": {
                    "goods_cats_list": [{"cat_id": 1, "cat_name": "furniture", "level": 1}]
                }
            },
            {
                "goods_cats_get_response": {
                    "goods_cats_list": [{"cat_id": 2, "cat_name": "chair", "level": 2}]
                }
            },
            {
                "goods_cat_rule_get_response": {
                    "goods_properties_rule": {"properties": [{"name": "品牌", "ref_pid": 32}]}
                }
            },
            {"property_value_search_response": {"list": [{"value": "Acme", "vid": 515}]}},
        ]
    )
    api = OfficialAPI(cats)
    assert (await api.get_category_tree(depth=2))[0].children[0].id == "2"
    assert await api.get_brands(2, "Ac") == [{"value": "Acme", "vid": 515}]
    assert cats.await_args.args == (
        "pdd.goods.template.property.value.search",
        {"ref_pid": 32, "cat_id": 2, "value": "Ac", "page_num": 1, "page_size": 100},
    )


async def test_orders_and_affiliate_reporting():
    invoke = AsyncMock(
        side_effect=[
            {
                "order_list_get_response": {
                    "order_list": [{"order_sn": "a", "order_amount": 110, "order_status": 2}]
                }
            },
            {"order_info_get_response": {"order_info": {"order_sn": "b", "pay_amount": "1.15"}}},
            {"statistics_data_response": {"data_list": [{"order_num": 12}]}},
            {"activity_response": {"tmc_aty_vo_list": [{"id": 1}]}},
            {
                "logistics_companies_get_response": {
                    "logistics_companies": [{"available": 0, "id": 8}]
                }
            },
        ]
    )
    api = OfficialAPI(invoke)
    assert (await api.get_affiliate_orders(90, 110))[0].amount == Decimal("1.10")
    assert (await api.get_order("b")).amount == Decimal("1.15")
    assert await api.get_affiliate_statistics(date(2025, 2, 2)) == [{"order_num": 12}]
    assert invoke.await_args.args[1]["statistics_type"] == 1
    assert await api.get_promotions(datetime(2025, 2, 2), datetime(2025, 2, 3)) == [{"id": 1}]
    assert await api.get_logistics_companies() == [{"available": 0, "id": 8}]
    with pytest.raises(ValueError):
        await api.get_affiliate_orders(0, 86401)


@pytest.mark.parametrize(
    "method",
    [
        "get_product_url",
        "get_product_reviews",
        "get_shop_rating",
        "get_shop_reviews",
        "search_by_barcode",
        "search_shops",
    ],
)
async def test_unsupported_operations_fail_before_network(method):
    invoke = AsyncMock()
    with pytest.raises(FeatureNotSupportedError):
        await getattr(OfficialAPI(invoke), method)("x")
    invoke.assert_not_awaited()
