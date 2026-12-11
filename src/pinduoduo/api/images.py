"""Input validation and global image search dispatch."""

from __future__ import annotations

import asyncio
import ipaddress
import socket
from collections.abc import Awaitable, Callable
from io import BytesIO
from pathlib import Path
from typing import Protocol, TypeAlias

import httpcore
import httpx
from PIL import Image, ImageOps

from ..exceptions import FeatureNotSupportedError, PinduoduoError
from ..models import Product

ImageInput: TypeAlias = str | Path | bytes | BytesIO | Image.Image
MAX_BYTES = 12 * 1024 * 1024
MAX_PIXELS = 20_000_000
FORMATS = ("JPEG", "PNG", "WEBP")


class ImageSearchProvider(Protocol):
    async def search(
        self, jpeg: bytes, *, source_url: str | None, limit: int, **filters: object
    ) -> list[Product]: ...


def _jpeg(image: Image.Image) -> bytes:
    if image.format is not None and image.format not in FORMATS:
        raise ValueError("Image must be JPEG, PNG or WebP")
    if not 0 < image.width * image.height <= MAX_PIXELS:
        raise ValueError("Image exceeds the 20 megapixel limit or is empty")
    image = ImageOps.exif_transpose(image)
    image.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
    rgba = image.convert("RGBA")
    canvas = Image.new("RGB", rgba.size, "white")
    canvas.paste(rgba, mask=rgba.getchannel("A"))
    out = BytesIO()
    canvas.save(out, format="JPEG", quality=85, optimize=True)
    return out.getvalue()


def normalize_image(image: ImageInput) -> bytes:
    """Decode only supported file formats and strip metadata. Keep stream position intact."""
    if isinstance(image, Image.Image):
        return _jpeg(image)
    if isinstance(image, (Path, str)):
        with Path(image).open("rb") as file:
            data = file.read(MAX_BYTES + 1)
    elif isinstance(image, BytesIO):
        if image.getbuffer().nbytes > MAX_BYTES:
            raise ValueError("Image exceeds the 12 MiB limit")
        data = image.getvalue()
    else:
        data = image
    if len(data) > MAX_BYTES:
        raise ValueError("Image exceeds the 12 MiB limit")
    try:
        with Image.open(BytesIO(data), formats=FORMATS) as decoded:
            return _jpeg(decoded)
    except (OSError, Image.DecompressionBombError) as exc:
        raise ValueError("Invalid, oversized or unsupported image") from exc


async def read_public_image(url: str) -> bytes:
    """Pin connections to a public address, preserving HTTPS hostname verification."""
    async with (
        asyncio.timeout(30),
        httpcore.AsyncConnectionPool(max_keepalive_connections=0) as pool,
    ):
        target = httpx.URL(url)
        for _ in range(4):
            if target.scheme not in ("http", "https") or not target.host or target.userinfo:
                raise ValueError("Image URL must be public HTTP(S) without credentials")
            port = target.port or (443 if target.scheme == "https" else 80)
            addresses = await asyncio.get_running_loop().getaddrinfo(
                target.host, port, type=socket.SOCK_STREAM
            )
            ips = [ipaddress.ip_address(str(row[4][0])) for row in addresses]
            if not ips or any(not ip.is_global or ip.is_multicast for ip in ips):
                raise ValueError("Image URL must resolve to a public unicast address")
            pinned = target.copy_with(host=str(ips[0]))
            async with pool.stream(
                "GET",
                str(pinned),
                headers={b"Host": target.netloc},
                extensions={"sni_hostname": target.raw_host.decode("ascii")},
            ) as response:
                headers = httpx.Headers(response.headers)
                if response.status in (301, 302, 303, 307, 308) and "location" in headers:
                    target = target.join(headers["location"])
                    continue
                if response.status != 200:
                    raise PinduoduoError(f"Image host returned HTTP {response.status}")
                buf = bytearray()
                async for chunk in response.aiter_stream():
                    if len(buf) + len(chunk) > MAX_BYTES:
                        raise ValueError("Image exceeds the 12 MiB limit")
                    buf.extend(chunk)
                return bytes(buf)
    raise ValueError("Image URL exceeded redirect limit")


class ImageAPI:
    def __init__(
        self,
        provider: ImageSearchProvider | None,
        *,
        read_url: Callable[[str], Awaitable[bytes]] = read_public_image,
    ) -> None:
        self.provider = provider
        self._read_url = read_url

    async def search_by_image(
        self, image: ImageInput, *, limit: int = 30, **filters: object
    ) -> list[Product]:
        if self.provider is None:
            raise FeatureNotSupportedError("Global image search requires a configured provider")
        if limit < 0:
            raise ValueError("limit must be nonnegative")
        if limit == 0:
            return []
        url: str | None = None
        if isinstance(image, str) and "://" in image:
            url = image
            image = await self._read_url(url)
        jpeg = await asyncio.to_thread(normalize_image, image)
        rows = await self.provider.search(jpeg, source_url=url, limit=limit, **filters)
        if any(row.similarity_score is not None for row in rows):
            rows = sorted(
                rows,
                key=lambda row: (
                    row.similarity_score if row.similarity_score is not None else float("-inf")
                ),
                reverse=True,
            )
        return rows[:limit]

    async def search_by_image_url(
        self, url: str, *, limit: int = 30, **filters: object
    ) -> list[Product]:
        if httpx.URL(url).scheme not in ("http", "https"):
            raise ValueError("Expected an HTTP(S) image URL")
        return await self.search_by_image(url, limit=limit, **filters)
