import asyncio
import itertools
import time
from decimal import Decimal
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest
from pydantic import SecretStr

from pinduoduo.auth import OAuth
from pinduoduo.config import Settings
from pinduoduo.exceptions import APIError, ConfigurationError, ResponseFormatError, TransportError
from pinduoduo.signing import encode_value, sign
from pinduoduo.transport import ARK_GATEWAY, GATEWAY, UPLOAD_GATEWAY, Transport, UploadFile


@pytest.fixture
def settings():
    return Settings(
        _env_file=None,
        client_id="sample-id",
        client_secret=SecretStr("sample-key"),
        access_token=SecretStr("example-token"),
        requests_per_second=5000,
        max_retries=1,
    )


def test_published_pop_vector():
    # Official API invocation guide, idStr=8EC06C399636041E.
    params = {
        "access_token": "asd78172s8ds9a921j9qqwda12312w1w21211",
        "client_id": "1",
        "data_type": "XML",
        "type": "pdd.order.number.list.get",
        "timestamp": "1480411125",
        "order_status": "1",
        "page": "1",
        "page_size": "10",
    }
    assert sign(params, "testSecret") == "E4DE3ED21002510DED352819E7AE6775"


def test_encode():
    assert encode_value(["键盘", True]) == '["键盘",true]'
    assert encode_value(Decimal("1.10")) == "1.10"
    assert encode_value(False) == "false"
    with pytest.raises(ValueError):
        encode_value(float("nan"))


def test_env_file_and_redaction(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text("PDD_CLIENT_SECRET=sensitive\nPDD_MAX_RETRIES=4\n")
    settings = Settings()
    assert settings.client_secret.get_secret_value() == "sensitive"
    assert settings.max_retries == 4
    assert "sensitive" not in repr(settings)


async def test_signed_fields(respx_mock, settings):
    route = respx_mock.post(GATEWAY).respond(json={"goods_search_response": {}})
    tx = Transport(settings)
    try:
        await tx.call(
            "pdd.ddk.goods.search",
            {
                "keyword": "机械键盘",
                "with_coupon": False,
                "range_list": [{"range_id": 0}],
                "unset": None,
            },
        )
        request = route.calls.last.request
        form = {k: v[0] for k, v in parse_qs(request.content.decode()).items()}
        assert form["sign"] == sign(form, "sample-key")
        assert form["range_list"] == '[{"range_id":0}]' and form["with_coupon"] == "false"
        assert form["access_token"] == "example-token"
        assert not request.url.query and "unset" not in form and "client_secret" not in form
        with pytest.raises(ValueError):
            await tx.call("pdd.ddk.goods.search", {"sign": "invalid"})
    finally:
        await tx.aclose()


async def test_cache_copies_and_invalidates_on_writes(settings, respx_mock):
    tx = Transport(settings)
    route = respx_mock.post(GATEWAY).respond(json={"result": [1]})
    try:
        value = await tx.call("pdd.time.get", read_only=True)
        value["result"].append(2)
        assert (await tx.call("pdd.time.get", read_only=True))["result"] == [1]
        assert route.call_count == 1
        await tx.call("pdd.goods.quantity.update")
        await tx.call("pdd.time.get", read_only=True)
        assert route.call_count == 3
    finally:
        await tx.aclose()


@pytest.mark.parametrize("read_only", [False, True])
async def test_transient_retry_only_on_read(settings, respx_mock, read_only):
    route = respx_mock.post(GATEWAY).mock(
        side_effect=[
            httpx.Response(503),
            httpx.Response(200, json={"response": {}}),
        ]
    )
    tx = Transport(settings)
    try:
        if read_only:
            assert await tx.call("pdd.time.get", read_only=True) == {"response": {}}
            assert route.call_count == 2
        else:
            with pytest.raises(TransportError) as exc:
                await tx.call("pdd.goods.quantity.update")
            assert route.call_count == 1 and exc.value.status_code == 503
    finally:
        await tx.aclose()


async def test_does_not_retry_before_long_retry_after(settings, respx_mock):
    tx = Transport(settings)
    route = respx_mock.post(GATEWAY).respond(status_code=429, headers={"Retry-After": "3600"})
    try:
        with pytest.raises(TransportError) as exc:
            await tx.call("pdd.time.get", read_only=True)
        assert route.call_count == 1 and exc.value.status_code == 429
    finally:
        await tx.aclose()


async def test_api_error_and_redacted_logs(settings, respx_mock, caplog):
    tx = Transport(settings)
    route = respx_mock.post(GATEWAY).respond(
        json={
            "error_response": {
                "error_code": 10019,
                "error_msg": "sample-key",
                "sub_msg": "example-token",
            }
        }
    )
    try:
        with caplog.at_level("DEBUG"), pytest.raises(APIError) as exc:
            await tx.call("pdd.time.get", read_only=True)
        assert exc.value.code == "10019" and route.call_count == 1
        assert "sample-key" not in str(exc.value) + caplog.text
        assert "example-token" not in str(exc.value) + caplog.text
    finally:
        await tx.aclose()


@pytest.mark.parametrize("body", [b"<html>", b"[]", b'{"error_response":"bad"}'])
async def test_malformed_response(settings, respx_mock, body):
    tx = Transport(settings)
    respx_mock.post(GATEWAY).respond(content=body)
    try:
        with pytest.raises(ResponseFormatError):
            await tx.call("pdd.time.get")
    finally:
        await tx.aclose()


async def test_oauth_exchange_refresh_and_callback_state(settings, respx_mock):
    tx = Transport(settings)
    oauth = OAuth(tx)
    url = oauth.authorization_url("https://example.org/callback?a=b", "once", audience="affiliate")
    assert urlsplit(url).netloc == "jinbao.pinduoduo.com"
    assert parse_qs(urlsplit(url).query)["redirect_uri"] == ["https://example.org/callback?a=b"]
    route = respx_mock.post(GATEWAY).mock(
        side_effect=[
            httpx.Response(
                200,
                json={
                    "pop_auth_token_create_response": {
                        "access_token": "new",
                        "refresh_token": "renew",
                    }
                },
            ),
            httpx.Response(
                200, json={"pop_auth_token_refresh_response": {"access_token": "rotated"}}
            ),
            httpx.Response(200, json={"response": {}}),
        ]
    )
    try:
        with pytest.raises(ValueError):
            await oauth.exchange_code("issued", state="no", expected_state="once")
        token = await oauth.exchange_code("issued", state="once", expected_state="once")
        assert "renew" not in repr(token)
        assert "access_token" not in parse_qs(route.calls.last.request.content.decode())
        await oauth.refresh_token(token.refresh_token)
        assert "access_token" not in parse_qs(route.calls.last.request.content.decode())
        await tx.call("pdd.time.get")
        assert parse_qs(route.calls.last.request.content.decode())["access_token"] == ["rotated"]
    finally:
        await tx.aclose()


async def test_ark_and_upload_gateways(settings, respx_mock):
    upload = respx_mock.post(UPLOAD_GATEWAY).respond(json={"response": {}})
    ark = respx_mock.post(ARK_GATEWAY).respond(json={"response": {}})
    tx = Transport(settings)
    try:
        await tx.call("pdd.erp.order.list.get")
        assert ark.call_count == 1
        await tx.call(
            "pdd.ddk.report.img.upload", {"image": UploadFile("sample.png", b"xyz", "image/png")}
        )
        req = upload.calls.last.request
        assert "multipart/form-data;" in req.headers["Content-Type"]
        assert b'filename="sample.png"' in req.content and b"xyz" in req.content
    finally:
        await tx.aclose()


async def test_pacing_and_concurrency(settings):
    times = []
    active = peak = 0

    async def handler(request):
        nonlocal active, peak
        times.append(time.monotonic())
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0.055)
        active -= 1
        return httpx.Response(200, json={"result": {}})

    cfg = settings.model_copy(update={"requests_per_second": 50, "max_concurrency": 2})
    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
        tx = Transport(cfg, http)
        await asyncio.gather(*(tx.call("pdd.time.get", {"i": i}) for i in range(5)))
        assert all(b - a >= 0.015 for a, b in itertools.pairwise(times))
        assert peak == 2
        await tx.aclose()
        assert not http.is_closed
        with pytest.raises(TransportError):
            await tx.call("pdd.time.get")


async def test_missing_credentials_are_local_error():
    tx = Transport(Settings(_env_file=None, client_id=None, client_secret=None))
    try:
        with pytest.raises(ConfigurationError):
            await tx.call("pdd.time.get")
    finally:
        await tx.aclose()


async def test_file_gateway_without_file_body(settings, respx_mock):
    tx = Transport(settings)
    route = respx_mock.post(UPLOAD_GATEWAY).respond(json={"response": {"upload_sign": "example"}})
    try:
        await tx.call("pdd.ddk.report.video.upload.part.init", {"content_type": "video/mp4"})
        req = route.calls.last.request
        assert req.headers["Content-Type"].startswith("multipart/form-data;")
        assert b'name="content_type"' in req.content and b"video/mp4" in req.content
    finally:
        await tx.aclose()
