"""OT Commerce global catalog and an independent, local embedding index."""

from __future__ import annotations

import asyncio
import hashlib
import math
from collections.abc import AsyncIterator, Callable, Sequence
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from datetime import UTC, datetime
from decimal import Decimal
from importlib import import_module
from io import BytesIO
from typing import Any, Protocol
from uuid import uuid4
from xml.etree.ElementTree import Element, SubElement, tostring

import httpx
from PIL import Image

from ..api.images import ImageInput, ImageSearchProvider, normalize_image
from ..exceptions import (
    ConfigurationError,
    FeatureNotSupportedError,
    PinduoduoError,
    ResponseFormatError,
)
from ..models import Product

__all__ = [
    "ClipEncoder",
    "ImagePublisher",
    "ImageSearchProvider",
    "LocalCatalogIndex",
    "OTAPIImageSearchProvider",
    "S3ImagePublisher",
]


class ImagePublisher(Protocol):
    def publish(self, jpeg: bytes) -> AbstractAsyncContextManager[str]: ...


class S3ImagePublisher:
    """Temporarily stage a normalized JPEG in an operator-controlled S3 bucket."""

    def __init__(self, bucket: str) -> None:
        if not bucket:
            raise ValueError("A bucket name is required")
        self.bucket = bucket

    @asynccontextmanager
    async def publish(self, jpeg: bytes) -> AsyncIterator[str]:
        try:
            boto3 = import_module("boto3")
        except ImportError:
            raise ConfigurationError("Install pinduoduo[image-upload] for S3 staging") from None
        s3 = await asyncio.to_thread(boto3.client, "s3")
        params = {"Bucket": self.bucket, "Key": f"pdd-image-search/{uuid4().hex}.jpg"}

        def upload() -> None:
            reply = s3.put_object(**params, Body=jpeg, ContentType="image/jpeg")
            if reply.get("VersionId"):
                params["VersionId"] = reply["VersionId"]

        # A worker thread can finish the PUT after its awaiting search is cancelled.
        # Wait for the assigned version before cleanup so cancellation cannot orphan it.
        pending_upload = asyncio.create_task(asyncio.to_thread(upload))
        try:
            await asyncio.shield(pending_upload)
            url = await asyncio.to_thread(
                s3.generate_presigned_url, "get_object", Params=params, ExpiresIn=900
            )
            yield url
        finally:
            try:
                await pending_upload
                await asyncio.to_thread(s3.delete_object, **params)
            finally:
                await asyncio.to_thread(s3.close)


def _mapping(value: object) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ResponseFormatError("Invalid OT Commerce response object")
    return value


def _product(row: dict[str, Any]) -> Product:
    if row.get("ProviderType") != "Pinduoduo":
        raise ResponseFormatError("OT Commerce returned an item outside the Pinduoduo catalog")
    title = row.get("OriginalTitle") or row.get("Title")
    if not row.get("Id") or not title:
        raise ResponseFormatError("OT Commerce item lacks an ID or title")
    # OriginalPrice does not identify the selected SKU, group or coupon basis.
    return Product(
        id=str(row["Id"]),
        title=title,
        source="otapi",
        raw_data=row,
        currency=(row.get("Price") or {}).get("OriginalCurrencyCode") or "CNY",
        brand=row.get("BrandName"),
        url=row.get("ExternalItemUrl"),
        shop_id=row.get("VendorId"),
        shop_name=row.get("VendorName"),
        images=[row["MainPictureUrl"]] if row.get("MainPictureUrl") else [],
        category_id=row.get("CategoryId"),
        sales_count=row.get("Volume"),
    )


class OTAPIImageSearchProvider:
    """Query the Pinduoduo catalog through the classic OT API JSON gateway."""

    def __init__(
        self,
        api_key: str,
        *,
        base_url: str | None = None,
        timeout: float = 30,
        publisher: ImagePublisher | None = None,
        secret: str | None = None,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        if not api_key:
            raise ConfigurationError("OT Commerce requires an instance key")
        base = httpx.URL(base_url or "https://otapi.net/service-json")
        if base.scheme != "https" or not base.host or base.userinfo or base.query or base.fragment:
            raise ConfigurationError("OT Commerce requires an HTTPS base URL")
        self._endpoint = str(base).rstrip("/") + "/BatchSearchItemsFrame"
        self._api_key = api_key
        self._secret = secret
        self.publisher = publisher
        self._owns_http = http_client is None
        self._http = http_client or httpx.AsyncClient(timeout=timeout)

    async def aclose(self) -> None:
        if self._owns_http:
            await self._http.aclose()

    async def search(
        self, jpeg: bytes, *, source_url: str | None, limit: int, **filters: object
    ) -> list[Product]:
        if limit < 0:
            raise ValueError("limit must be nonnegative")
        if limit == 0:
            return []
        names = {
            "min_price": "MinPrice",
            "max_price": "MaxPrice",
            "brand_id": "BrandId",
            "category_id": "CategoryId",
            "shop_id": "VendorId",
            "min_sales": "MinVolume",
            "min_shop_rating": "MinVendorRating",
            "max_sales": "MaxVolume",
        }
        xml = Element("SearchItemsParameters")
        SubElement(xml, "Provider").text = "Pinduoduo"
        for name, value in filters.items():
            if name not in names:
                raise FeatureNotSupportedError(f"OT Commerce image filter unsupported: {name}")
            SubElement(xml, names[name]).text = str(value)
        if self.publisher is not None:
            async with self.publisher.publish(jpeg) as url:
                SubElement(xml, "ImageUrl").text = url
                return await self._collect(xml, limit)
        if source_url is None:
            raise FeatureNotSupportedError(
                "OT Commerce requires an image URL. Configure PDD_IMAGE_UPLOAD_BUCKET "
                "or supply an ImagePublisher for local image uploads."
            )
        SubElement(xml, "ImageUrl").text = source_url
        return await self._collect(xml, limit)

    async def _collect(self, xml: Element, limit: int) -> list[Product]:
        result: dict[str, Product] = {}
        position = 0
        while len(result) < limit:
            frame_size = min(limit - len(result), 50)
            params = {
                "instanceKey": self._api_key,
                "language": "en",
                "blockList": "",
                "xmlParameters": tostring(xml, encoding="unicode"),
                "framePosition": str(position),
                "frameSize": str(frame_size),
            }
            if self._secret:
                params["timestamp"] = datetime.now(UTC).strftime("%Y%m%d%H%M%S")
                data = "".join(params[k] for k in sorted(params))
                params["signature"] = hashlib.sha256(
                    f"BatchSearchItemsFrame{data}{self._secret}".encode()
                ).hexdigest()
            try:
                response = await self._http.post(
                    self._endpoint, data=params, follow_redirects=False
                )
            except httpx.RequestError:
                raise PinduoduoError("OT Commerce image search transport failure") from None
            if response.status_code != 200:
                raise PinduoduoError(f"OT Commerce returned HTTP {response.status_code}")
            try:
                envelope = _mapping(response.json(parse_float=Decimal))
            except ValueError:
                raise ResponseFormatError("Invalid OT Commerce JSON") from None
            if "ErrorCode" not in envelope:
                raise ResponseFormatError("OT Commerce response lacks ErrorCode")
            if envelope["ErrorCode"] != "Ok":
                # Do not copy echoed input, credentials or diagnostic response bodies.
                raise PinduoduoError(
                    "OT Commerce rejected the image search; check access and quota"
                )
            items = _mapping(_mapping(_mapping(envelope.get("Result")).get("Items")).get("Items"))
            rows = items.get("Content")
            if not isinstance(rows, list):
                raise ResponseFormatError("OT Commerce response lacks the item list")
            previous = len(result)
            for raw in rows:
                product = _product(_mapping(raw))
                result.setdefault(product.id, product)
            position += len(rows)
            total = items.get("TotalCount")
            if len(result) == previous or (isinstance(total, int) and position >= total):
                break
            if total is None and len(rows) < frame_size:
                break
        return list(result.values())[:limit]


class ClipEncoder:
    """Sentence Transformers CLIP encoder; only instantiated on explicit request."""

    def __init__(self, model_name: str = "sentence-transformers/clip-ViT-B-32") -> None:
        try:
            sentence_transformers = import_module("sentence_transformers")
        except ImportError:
            raise ConfigurationError("Install pinduoduo[clip] to use CLIP") from None
        self._model = sentence_transformers.SentenceTransformer(model_name, trust_remote_code=False)

    def __call__(self, image: Image.Image) -> Sequence[float]:
        values: list[float] = self._model.encode(
            image, convert_to_numpy=True, show_progress_bar=False
        ).tolist()
        return values


class LocalCatalogIndex:
    """In-memory cosine nearest neighbours over explicitly added catalog images."""

    def __init__(self, encoder: Callable[[Image.Image], Sequence[float]]) -> None:
        self._encoder = encoder
        self._rows: dict[tuple[str, str], tuple[Product, tuple[float, ...]]] = {}
        self._dimension: int | None = None

    def _vector(self, image: ImageInput) -> tuple[float, ...]:
        with Image.open(BytesIO(normalize_image(image))) as rgb:
            raw = tuple(float(n) for n in self._encoder(rgb))
        norm = math.hypot(*raw)
        if not math.isfinite(norm) or norm == 0:
            raise ValueError("Encoder produced a nonfinite or zero vector")
        if self._dimension is not None and len(raw) != self._dimension:
            raise ValueError("Inconsistent embedding dimensions")
        return tuple(v / norm for v in raw)

    def add(self, product: Product, image: ImageInput) -> None:
        vector = self._vector(image)
        self._dimension = len(vector)
        self._rows[product.source, product.id] = (product.model_copy(deep=True), vector)

    def search(self, image: ImageInput, *, limit: int = 30) -> list[Product]:
        if limit < 0:
            raise ValueError("limit must be nonnegative")
        if not self._rows or not limit:
            return []
        query = self._vector(image)
        matches = [
            (math.fsum(a * b for a, b in zip(query, vector, strict=True)), row)
            for row, vector in self._rows.values()
        ]
        matches.sort(key=lambda match: match[0], reverse=True)
        return [
            row.model_copy(deep=True, update={"similarity_score": score})
            for score, row in matches[:limit]
        ]
