"""Shared contract for official API groups."""

from collections.abc import Awaitable, Callable, Mapping
from decimal import Decimal
from typing import Any

from pinduoduo.exceptions import FeatureNotSupportedError, ResponseFormatError

Object = dict[str, Any]
Invoke = Callable[[str, Object], Awaitable[Object]]


class OfficialGroup:
    def __init__(self, invoke: Invoke, pid: str | None = None) -> None:
        self._invoke = invoke
        self._pid = pid

    async def _body(self, method: str, params: Object) -> Object:
        response = await self._invoke(method, params)
        payloads = [v for k, v in response.items() if k.endswith("_response")]
        if len(payloads) != 1 or not isinstance(payloads[0], dict):
            raise ResponseFormatError(f"Malformed response envelope for {method}")
        return dict(payloads[0])

    def _affiliate_params(self) -> Object:
        return {"pid": self._pid} if self._pid else {}


def records(data: Mapping[str, Any], field: str) -> list[Object]:
    value = data.get(field)
    if not isinstance(value, list) or any(not isinstance(v, dict) for v in value):
        raise ResponseFormatError(f"Expected an API list of objects in {field}")
    return value


def yuan(fen: Any) -> Decimal | None:
    if fen is None:
        return None
    value = Decimal(str(fen))
    if not value.is_finite() or value != value.to_integral_value():
        raise ValueError("Expected integer fen")
    return value.scaleb(-2)


def identifier(value: Any) -> str | None:
    return str(value) if value is not None else None


def required_text(data: Object, field: str) -> str:
    value = data.get(field)
    if not isinstance(value, (int, str)) or isinstance(value, bool) or not str(value):
        raise ResponseFormatError(f"Missing API identifier or name in {field}")
    return str(value)


def unsupported(feature: str, reason: str) -> FeatureNotSupportedError:
    return FeatureNotSupportedError(f"{feature}: {reason}")


def pagination(limit: int, page_size: int) -> None:
    if limit < 0 or not 1 <= page_size <= 100:
        raise ValueError("limit must be nonnegative and page_size must be between 1 and 100")
