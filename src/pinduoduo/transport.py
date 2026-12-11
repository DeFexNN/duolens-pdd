"""Pooled asynchronous POP form transport, scoped to one application and account."""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import re
import time
from collections import OrderedDict
from collections.abc import Mapping
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import Any

import httpx
from pydantic import SecretStr
from tenacity import (
    AsyncRetrying,
    RetryCallState,
    retry_if_exception_type,
    stop_after_attempt,
    wait_random_exponential,
)

from .config import Settings
from .exceptions import APIError, ConfigurationError, ResponseFormatError, TransportError
from .signing import encode_value, sign

GATEWAY = "https://gw-api.pinduoduo.com/api/router"
UPLOAD_GATEWAY = "https://gw-upload.pinduoduo.com/api/upload"
ARK_GATEWAY = "https://ark-api.pinduoduo.com/ark/router"
ARK_METHODS = frozenset(
    {
        "pdd.erp.order.list.get",
        "pdd.erp.oub.list.get",
        "pdd.erp.refund.list.get",
        "pdd.tail.express.trace.sync",
        "pdd.trace.source.upload.plan.info",
        "pdd.trace.source.upload.code.info",
        "pdd.trace.source.query.goods.info",
    }
)
UPLOAD_METHODS = frozenset(
    {
        "pdd.goods.filespace.image.upload",
        "pdd.goods.img.upload",
        "pdd.goods.video.upload",
        "pdd.ddk.report.img.upload",
        "pdd.ddk.report.video.upload",
        "pdd.ddk.report.video.upload.part",
        "pdd.ddk.report.video.upload.part.init",
        "pdd.ddk.report.video.upload.part.complete",
    }
)
_TOKEN_METHODS = {"pdd.pop.auth.token.create", "pdd.pop.auth.token.refresh"}
_RESERVED = {"type", "client_id", "client_secret", "timestamp", "access_token", "sign", "data_type"}
_LOG = logging.getLogger("pinduoduo.transport")


@dataclass(frozen=True, slots=True)
class UploadFile:
    """Value of a documented FILE parameter for the multipart upload gateway."""

    filename: str
    content: bytes = field(repr=False)
    content_type: str = "application/octet-stream"


class _TransientError(TransportError):
    def __init__(self, status: int | None = None, delay: float = 0.0):
        message = f"Temporary HTTP {status}" if status else "Temporary network failure"
        super().__init__(message, status_code=status)
        self.delay = delay


def _retry_after(value: str | None) -> float:
    if not value:
        return 0.0
    if value.isascii() and value.isdigit():
        try:
            return float(value)
        except OverflowError:
            return float("inf")
    try:
        dt = parsedate_to_datetime(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=UTC)
        return max(0.0, (dt - datetime.now(UTC)).total_seconds())
    except (ValueError, OverflowError, TypeError):
        return 0.0


class Transport:
    """Call only confirmed reads with read_only=True, enabling retries and caching."""

    def __init__(self, settings: Settings, http_client: httpx.AsyncClient | None = None) -> None:
        self.settings = settings
        self._client = (
            http_client
            if http_client is not None
            else httpx.AsyncClient(
                timeout=settings.timeout,
                limits=httpx.Limits(
                    max_connections=settings.max_concurrency,
                    max_keepalive_connections=settings.max_concurrency,
                ),
            )
        )
        self._own_client = http_client is None
        self._closed = False
        self._token = settings.access_token
        self.token_scopes: frozenset[str] | None = None
        self._slots = asyncio.Semaphore(settings.max_concurrency)
        self._rate_lock = asyncio.Lock()
        self._next_request = 0.0
        self._cache: OrderedDict[str, tuple[float, dict[str, Any]]] = OrderedDict()
        self._generation = 0

    @property
    def has_access_token(self) -> bool:
        return bool(self._token and self._token.get_secret_value())

    def set_access_token(self, token: SecretStr | None, scopes: list[str] | None = None) -> None:
        self._token = token
        self.token_scopes = None if scopes is None else frozenset(scopes)
        self._invalidate()

    def _invalidate(self) -> None:
        self._generation += 1
        self._cache.clear()

    async def aclose(self) -> None:
        self._closed = True
        self._invalidate()
        if self._own_client:
            await self._client.aclose()

    async def _pace(self) -> None:
        async with self._rate_lock:
            delay = self._next_request - time.monotonic()
            if delay > 0:
                await asyncio.sleep(delay)
            self._next_request = time.monotonic() + 1 / self.settings.requests_per_second

    async def call(
        self, method: str, params: Mapping[str, Any] | None = None, *, read_only: bool = False
    ) -> dict[str, Any]:
        if self._closed:
            raise TransportError("Client is closed")
        if not re.fullmatch(r"pdd(?:\.[a-z0-9_]+)+", method):
            raise ValueError("Expected a Pinduoduo API method name")
        client_id, secret = self.settings.client_id, self.settings.client_secret
        if not client_id or not secret or not secret.get_secret_value():
            raise ConfigurationError("Configure PDD_CLIENT_ID and PDD_CLIENT_SECRET")
        params = params or {}
        if _RESERVED.intersection(params):
            raise ValueError("Client-managed protocol parameters cannot be overridden")
        data = {"type": method, "client_id": client_id, "data_type": "JSON"}
        if method not in _TOKEN_METHODS and self.has_access_token and self._token is not None:
            data["access_token"] = self._token.get_secret_value()
        files: dict[str, tuple[str, bytes, str]] = {}
        for key, value in params.items():
            if isinstance(value, UploadFile):
                files[key] = (value.filename, value.content, value.content_type)
            elif value is not None and value != "":
                data[key] = encode_value(value)

        gateway = self.settings.gateway_overrides.get(method)
        if gateway is None:
            if files or method in UPLOAD_METHODS:
                gateway = "upload"
            else:
                gateway = "ark" if method in ARK_METHODS else "router"
        if files and gateway != "upload":
            raise ValueError("FILE parameters require the upload gateway")
        endpoint = {"router": GATEWAY, "ark": ARK_GATEWAY, "upload": UPLOAD_GATEWAY}[gateway]
        read_only = read_only and gateway != "upload" and method not in _TOKEN_METHODS
        generation = self._generation
        cache_key: str | None = None
        if read_only and self.settings.cache_enabled and self.settings.cache_ttl:
            cache_key = hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
            entry = self._cache.get(cache_key)
            if entry is not None and time.monotonic() < entry[0]:
                self._cache.move_to_end(cache_key)
                return deepcopy(entry[1])

        try:
            result = await self._send(endpoint, data, files, secret, read_only=read_only)
        finally:
            if not read_only:
                # Even a timeout can mean the server committed the mutation.
                self._invalidate()
        if cache_key is not None and generation == self._generation:
            self._cache[cache_key] = (time.monotonic() + self.settings.cache_ttl, deepcopy(result))
            self._cache.move_to_end(cache_key)
            if len(self._cache) > self.settings.cache_max_entries:
                self._cache.popitem(last=False)
        return result

    async def _send(
        self,
        gateway: str,
        data: dict[str, str],
        files: dict[str, tuple[str, bytes, str]],
        secret: SecretStr,
        *,
        read_only: bool,
    ) -> dict[str, Any]:
        method = data["type"]
        jitter = wait_random_exponential(multiplier=0.25, max=8.0)

        def wait(state: RetryCallState) -> float:
            exc = state.outcome.exception() if state.outcome else None
            return max(jitter(state), exc.delay if isinstance(exc, _TransientError) else 0.0)

        retrying = AsyncRetrying(
            stop=stop_after_attempt(1 + self.settings.max_retries if read_only else 1),
            retry=retry_if_exception_type(_TransientError),
            wait=wait,
            reraise=True,
        )
        async for attempt in retrying:
            with attempt:
                async with self._slots:
                    await self._pace()
                    body = dict(data, timestamp=str(int(time.time())))
                    body["sign"] = sign(body, secret.get_secret_value())
                    multipart: dict[str, tuple[None, str] | tuple[str, bytes, str]] = {}
                    if gateway == UPLOAD_GATEWAY:
                        multipart.update({key: (None, value) for key, value in body.items()})
                        multipart.update(files)
                    try:
                        response = await self._client.post(
                            gateway,
                            data=None if multipart else body,
                            files=multipart or None,
                            timeout=self.settings.timeout,
                            follow_redirects=False,
                        )
                    except httpx.TransportError:
                        raise _TransientError() from None
                _LOG.debug(
                    "pdd.response",
                    extra={
                        "pdd_method": method,
                        "http_status": response.status_code,
                        "attempt": attempt.retry_state.attempt_number,
                    },
                )
                if response.status_code in {408, 429, 500, 502, 503, 504}:
                    delay = _retry_after(response.headers.get("Retry-After"))
                    if delay <= self.settings.timeout:
                        raise _TransientError(response.status_code, delay)
                if not response.is_success:
                    raise TransportError(
                        f"Pinduoduo returned HTTP {response.status_code}",
                        status_code=response.status_code,
                    )
                try:
                    result = response.json()
                except (ValueError, UnicodeError):
                    raise ResponseFormatError("Expected a JSON response") from None
                if not isinstance(result, dict):
                    raise ResponseFormatError("Expected a JSON object from Pinduoduo")
                if "error_response" in result:
                    error = result["error_response"]
                    if not isinstance(error, dict):
                        raise ResponseFormatError("Invalid Pinduoduo error_response")
                    code = str(error.get("error_code", "unknown"))
                    raise APIError(code if code.isdecimal() else "unknown", error)
                return result
        raise RuntimeError("Retry iterator exited without an attempt")
