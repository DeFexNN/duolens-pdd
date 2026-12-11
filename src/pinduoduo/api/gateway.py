import json
from collections.abc import Mapping
from importlib.resources import files
from typing import Any, TypedDict

from ..exceptions import ConfigurationError
from ..transport import Transport


class MethodInfo(TypedDict):
    access: str
    scope: str
    read_only: bool


CATALOG: dict[str, MethodInfo] = json.loads(
    files("pinduoduo.api").joinpath("catalog.json").read_text(encoding="utf-8")
)


class Writes:
    """Explicit operations. A single attempt preserves unknown remote outcomes."""

    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    async def call(self, method: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
        return await self._transport.call(method, dict(params or {}), read_only=False)

    async def generate_affiliate_link(
        self, goods_sign: str, *, pid: str | None = None, search_id: str | None = None
    ) -> dict[str, Any]:
        promotion_id = pid or self._transport.settings.pid
        if not promotion_id:
            raise ConfigurationError("Set PDD_PID or supply pid")
        params: dict[str, Any] = {"p_id": promotion_id, "goods_sign_list": [goods_sign]}
        if search_id is not None:
            params["search_id"] = search_id
        return await self.call("pdd.ddk.goods.promotion.url.generate", params)
