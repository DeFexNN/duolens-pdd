"""Logistics directory and supported carrier flags."""

from pinduoduo.api import Object, OfficialGroup, records


class LogisticsAPI(OfficialGroup):
    async def get_logistics_companies(self) -> list[Object]:
        return records(await self._body("pdd.logistics.companies.get", {}), "logistics_companies")
