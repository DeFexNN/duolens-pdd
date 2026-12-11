import csv
import io
import json
from urllib.parse import parse_qs

import httpx
import pytest
from pydantic import SecretStr
from typer.testing import CliRunner

from pinduoduo import AsyncPinduoduoClient, FeatureNotSupportedError, PinduoduoClient, Settings
from pinduoduo.api.gateway import CATALOG
from pinduoduo.cli import app
from pinduoduo.exceptions import ConfigurationError
from pinduoduo.models import Product
from pinduoduo.utils.translation import DeepLTranslationProvider


def test_sync_public_search():
    def handler(req):
        assert parse_qs(req.content.decode())["keyword"] == ["RTX"]
        return httpx.Response(
            200,
            json={
                "goods_search_response": {
                    "goods_list": [{"goods_sign": "s", "goods_name": "RTX", "min_group_price": 399}]
                }
            },
        )

    http = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    settings = Settings(client_id="test", client_secret=SecretStr("test"))
    with PinduoduoClient(settings, http_client=http) as client:
        (product,) = client.search_by_text("RTX", limit=1)
        assert product.price is None and str(product.min_price) == "3.99"
        assert client.get_recommended_products(limit=0) == []
    with pytest.raises(ConfigurationError):
        client.search_by_text("RTX")


async def test_write_boundary_and_unknown_rpc():
    calls = []

    def handler(req):
        calls.append(parse_qs(req.content.decode()))
        return httpx.Response(200, json={"response": {"ok": True}})

    async with (
        httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http,
        AsyncPinduoduoClient(
            Settings(client_id="app", client_secret=SecretStr("key"), pid="pid"),
            http_client=http,
            granted_scopes=["pdd.ddk.goods.search"],
        ) as c,
    ):
        for name in ["pdd.waybill.get", "pdd.order.update.address", "pdd.example.future"]:
            with pytest.raises(FeatureNotSupportedError):
                await c.call(name)
        assert not calls
        await c.call("pdd.example.future", allow_write=True)
        await c.writes.generate_affiliate_link("sign")
        assert calls[-1]["goods_sign_list"] == ['["sign"]']
        assert c.capabilities()["methods"]["pdd.ddk.goods.search"] == "granted"


async def test_licensed_provider_selective_override():
    class Supplier:
        features = ("search_by_barcode",)

        async def lookup(self, feature, arguments):
            assert feature == "search_by_barcode" and arguments == {"barcode": "abc"}
            return [
                {"id": "id", "title": "test", "source": "supplier", "raw_data": {"barcode": "abc"}}
            ]

    async with AsyncPinduoduoClient(catalog_provider=Supplier()) as c:
        (item,) = await c.search_by_barcode("abc")
        assert isinstance(item, Product) and item.raw_data["barcode"] == "abc"
        with pytest.raises(FeatureNotSupportedError):
            await c.get_product_reviews("other")


def test_doctor_and_capabilities_outputs():
    runner = CliRunner()
    for fmt in ["json", "table", "csv"]:
        res = runner.invoke(app, ["doctor", "--format", fmt])
        assert res.exit_code == 0, res.exception
        if fmt == "json":
            assert json.loads(res.stdout)["catalog_size"] == len(CATALOG)
        elif fmt == "csv":
            assert next(csv.DictReader(io.StringIO(res.stdout)))["catalog_size"] == str(
                len(CATALOG)
            )
        else:
            assert res.stdout.strip()
    data = json.loads(runner.invoke(app, ["capabilities", "--format", "json"]).stdout)
    assert any(row["feature"] == "pdd.ddk.goods.search" for row in data)


async def test_deepl_provider():
    def handler(req):
        assert req.headers["Authorization"] == "DeepL-Auth-Key key"
        assert json.loads(req.content)["target_lang"] == "UK"
        return httpx.Response(200, json={"translations": [{"text": "миша"}]})

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
        assert (
            await DeepLTranslationProvider(http, SecretStr("key")).translate(
                "鼠标", source="zh", target="uk"
            )
            == "миша"
        )


def test_cli_search_json_through_gateway(monkeypatch, respx_mock):
    monkeypatch.setenv("PDD_CLIENT_ID", "app")
    monkeypatch.setenv("PDD_CLIENT_SECRET", "demo")
    respx_mock.post("https://gw-api.pinduoduo.com/api/router").respond(
        json={
            "goods_search_response": {
                "goods_list": [{"goods_sign": "gs", "goods_name": "GPU", "min_group_price": 123}]
            }
        }
    )
    result = CliRunner().invoke(app, ["search", "RTX", "--limit", "1", "--format", "json"])
    assert result.exit_code == 0, result.exception
    (item,) = json.loads(result.stdout)
    assert (item["id"], item["price"], item["min_price"]) == ("gs", None, "1.23")


async def test_oauth_scope_visible_in_capabilities(respx_mock):
    respx_mock.post("https://gw-api.pinduoduo.com/api/router").respond(
        json={
            "pop_auth_token_create_response": {
                "access_token": "token",
                "scope": ["pdd.order.list.get"],
            }
        }
    )
    async with AsyncPinduoduoClient(
        Settings(client_id="app", client_secret=SecretStr("key"))
    ) as client:
        await client.oauth.exchange_code("code", state="nonce", expected_state="nonce")
        capabilities = client.capabilities()
        assert capabilities["permission_source"] == "oauth-response"
        assert capabilities["methods"]["pdd.order.list.get"] == "granted"
