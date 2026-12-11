from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from io import BytesIO
from pathlib import Path
from urllib.parse import parse_qs
from xml.etree.ElementTree import fromstring

import httpx
import pytest
from PIL import Image

from pinduoduo.api.images import ImageAPI, normalize_image, read_public_image
from pinduoduo.exceptions import FeatureNotSupportedError, PinduoduoError, ResponseFormatError
from pinduoduo.models import Product
from pinduoduo.providers.image_search import LocalCatalogIndex, OTAPIImageSearchProvider


def picture(fmt="PNG", color="red"):
    data = BytesIO()
    Image.new("RGB", (32, 16), color=color).save(data, format=fmt)
    return data.getvalue()


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "WEBP"])
def test_decode_formats_and_sources(tmp_path: Path, fmt):
    data = picture(fmt)
    path = tmp_path / "photo"
    path.write_bytes(data)
    stream = BytesIO(data)
    stream.seek(2)
    with Image.open(BytesIO(data)) as image:
        for source in (path, str(path), stream, data, image):
            with Image.open(BytesIO(normalize_image(source))) as out:
                assert out.format == "JPEG" and out.size == (32, 16)
    assert stream.tell() == 2


def test_validation_limits():
    for invalid in (picture("GIF"), b"broken", bytes(12 * 1024 * 1024 + 1)):
        with pytest.raises(ValueError):
            normalize_image(invalid)
    with pytest.raises(ValueError):
        normalize_image(Image.new("1", (5000, 5000)))


@pytest.mark.parametrize("url", ["file:///tmp/photo", "http://127.0.0.1/photo", "http://[::1]/x"])
async def test_nonpublic_url_rejected(url):
    with pytest.raises(ValueError):
        await read_public_image(url)


async def test_provider_ranking():
    class Scored:
        async def search(self, jpeg, *, source_url, limit, **filters):
            return [
                Product(id=str(i), title="Test", similarity_score=s, source="licensed")
                for i, s in enumerate([None, 0.4, 0.8])
            ]

    results = await ImageAPI(Scored()).search_by_image(picture())
    assert [p.id for p in results] == ["2", "1", "0"]
    with pytest.raises(FeatureNotSupportedError):
        await ImageAPI(None).search_by_image(picture())


def frame(rows, total):
    return {
        "ErrorCode": "Ok",
        "Result": {"Items": {"Items": {"Content": rows, "TotalCount": total}}},
    }


def item(id):
    return {
        "Id": id,
        "OriginalTitle": "商品",
        "ProviderType": "Pinduoduo",
        "Price": {"OriginalPrice": 2.2, "OriginalCurrencyCode": "CNY"},
    }


async def test_upload_search_pagination_and_cleanup():
    events = []

    class Publisher:
        @asynccontextmanager
        async def publish(self, jpeg: bytes) -> AsyncIterator[str]:
            assert jpeg[:2] == b"\xff\xd8"
            events.append("upload")
            try:
                yield "https://image.example/temporary?x=1&y=2"
            finally:
                events.append("delete")

    async def handler(req):
        assert req.method == "POST" and req.url.path == "/service-json/BatchSearchItemsFrame"
        assert not req.url.query
        params = parse_qs(req.content.decode())
        xml = fromstring(params["xmlParameters"][0])
        assert xml.findtext("Provider") == "Pinduoduo"
        assert xml.findtext("ImageUrl") == "https://image.example/temporary?x=1&y=2"
        assert xml.findtext("MinPrice") == "15" and params["instanceKey"] == ["fixture-key"]
        offset = int(params["framePosition"][0])
        events.append(offset)
        return httpx.Response(200, json=frame([item(str(offset + 1))], 2))

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
        provider = OTAPIImageSearchProvider("fixture-key", publisher=Publisher(), http_client=http)
        products = await ImageAPI(provider).search_by_image(picture(), limit=2, min_price=15)
        assert [p.id for p in products] == ["1", "2"]
        assert products[0].raw_data["Price"]["OriginalPrice"]
        assert products[0].price is None and products[0].similarity_score is None
        assert events == ["upload", 0, 1, "delete"]


@pytest.mark.parametrize(
    "payload,exc",
    [
        ({"ErrorCode": "AccessDenied"}, PinduoduoError),
        ({}, ResponseFormatError),
        (frame([item("1") | {"ProviderType": "Taobao"}], 1), ResponseFormatError),
        ({"ErrorCode": "Ok", "Result": {}}, ResponseFormatError),
    ],
)
async def test_remote_failures_are_distinct_from_no_matches(payload, exc):
    async def read(url):
        return picture()

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(lambda req: httpx.Response(200, json=payload))
    ) as http:
        provider = OTAPIImageSearchProvider("fixture-key", http_client=http)
        api = ImageAPI(provider, read_url=read)
        with pytest.raises(exc):
            await api.search_by_image_url("https://images.example/test.png")
        with pytest.raises(FeatureNotSupportedError):
            await api.search_by_image(picture())
        with pytest.raises(FeatureNotSupportedError):
            await api.search_by_image_url("https://images.example/x.png", rating=4)


def test_catalog_vectors_scores_and_isolation():
    def rgb(image):
        return image.getpixel((0, 0))

    index = LocalCatalogIndex(rgb)
    red = Product(id="1", title="red", source="inventory")
    blue = Product(id="2", title="blue", source="inventory")
    index.add(blue, picture(color="blue"))
    index.add(red, picture())
    results = index.search(picture())
    assert [p.id for p in results] == ["1", "2"]
    assert results[0].similarity_score == pytest.approx(1)
    assert results[1].similarity_score < 0.05
    assert red.similarity_score is None


async def test_s3_publisher_version_cleanup(monkeypatch):
    from types import SimpleNamespace

    from pinduoduo.providers.image_search import S3ImagePublisher

    seen = []

    class S3:
        def put_object(self, **kwargs):
            assert kwargs["ContentType"] == "image/jpeg"
            seen.append("put")
            return {"VersionId": "7"}

        def generate_presigned_url(self, method, *, Params, ExpiresIn):
            assert method == "get_object" and Params["VersionId"] == "7"
            assert 0 < ExpiresIn <= 900
            seen.append("presign")
            return "https://example.test/signed"

        def delete_object(self, **kwargs):
            assert kwargs["VersionId"] == "7"
            seen.append("delete")

        def close(self):
            seen.append("close")

    monkeypatch.setattr(
        "pinduoduo.providers.image_search.import_module",
        lambda _: SimpleNamespace(client=lambda _: S3()),
    )
    with pytest.raises(RuntimeError):
        async with S3ImagePublisher("bucket").publish(picture("JPEG")) as url:
            assert url.startswith("https://")
            raise RuntimeError("search failed")
    assert seen == ["put", "presign", "delete", "close"]


@pytest.mark.integration
async def test_live_otapi_opt_in():
    import os

    if os.environ.get("PDD_RUN_IMAGE_INTEGRATION") != "1":
        pytest.skip("Set PDD_RUN_IMAGE_INTEGRATION=1 to run a billable URL search")
    provider = OTAPIImageSearchProvider(os.environ["PDD_IMAGE_SEARCH_API_KEY"])
    try:
        rows = await ImageAPI(provider).search_by_image_url(
            os.environ["PDD_TEST_IMAGE_URL"], limit=1
        )
        assert len(rows) <= 1
    finally:
        await provider.aclose()


async def test_cancel_pending_upload_deletes_committed_version(monkeypatch):
    import asyncio
    import threading
    from types import SimpleNamespace

    from pinduoduo.providers.image_search import S3ImagePublisher

    started = asyncio.Event()
    finish = threading.Event()
    loop = asyncio.get_running_loop()
    events = []

    class S3:
        def put_object(self, **kwargs):
            loop.call_soon_threadsafe(started.set)
            assert finish.wait(3)
            return {"VersionId": "after-cancellation"}

        def delete_object(self, **kwargs):
            events.append(kwargs["VersionId"])

        def close(self):
            events.append("close")

    monkeypatch.setattr(
        "pinduoduo.providers.image_search.import_module",
        lambda _: SimpleNamespace(client=lambda _: S3()),
    )

    async def publish():
        async with S3ImagePublisher("bucket").publish(b"test"):
            pytest.fail("cancelled uploads must not run the search")

    task = asyncio.create_task(publish())
    await asyncio.wait_for(started.wait(), 3)
    task.cancel()
    finish.set()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert events == ["after-cancellation", "close"]
