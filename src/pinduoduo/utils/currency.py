"""Dated CNY to UAH conversion. Clients own the injected HTTP session."""

import json
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import Protocol

import httpx

from ..exceptions import ResponseFormatError


class CurrencyProvider(Protocol):
    async def uah_per_cny(self, day: date) -> Decimal: ...


class NBUCurrencyProvider:
    def __init__(self, http: httpx.AsyncClient) -> None:
        self.http = http

    async def uah_per_cny(self, day: date) -> Decimal:
        date_arg = day.strftime("%Y%m%d")
        response = await self.http.get(
            "https://bank.gov.ua/NBU_Exchange/exchange_site",
            params={"start": date_arg, "end": date_arg, "valcode": "cny", "json": ""},
        )
        response.raise_for_status()
        records = json.loads(response.content, parse_float=Decimal)
        if isinstance(records, list):
            for row in records:
                if (
                    isinstance(row, dict)
                    and row.get("cc") == "CNY"
                    and row.get("exchangedate") == day.strftime("%d.%m.%Y")
                ):
                    rate = row.get("rate_per_unit")
                    if isinstance(rate, (int, Decimal)) and Decimal(rate).is_finite() and rate > 0:
                        return Decimal(rate)
        raise ResponseFormatError("NBU returned no CNY rate for the requested date")


async def cny_to_uah(amount: Decimal, day: date, provider: CurrencyProvider) -> Decimal:
    return (amount * await provider.uah_per_cny(day)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
