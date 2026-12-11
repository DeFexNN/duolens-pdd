"""Affiliate reporting. The order API exposes a single page per call."""

from datetime import date, datetime

from pinduoduo.api import Object, OfficialGroup, records, required_text, yuan
from pinduoduo.models import Order


class AffiliateAPI(OfficialGroup):
    async def get_affiliate_orders(
        self, start_update_time: int, end_update_time: int, *, page: int = 1, page_size: int = 50
    ) -> list[Order]:
        if not 0 <= end_update_time - start_update_time <= 86400:
            raise ValueError("Pass a nonnegative time window of at most 24 hours")
        if not 1 <= page <= 10000 or not 10 <= page_size <= 100:
            raise ValueError("page must be 1..10000 and page_size 10..100")
        body = await self._body(
            "pdd.ddk.order.list.increment.get",
            {
                "start_update_time": start_update_time,
                "end_update_time": end_update_time,
                "page": page,
                "page_size": page_size,
            },
        )
        return [
            Order(
                id=required_text(row, "order_sn"),
                amount=yuan(row.get("order_amount")),
                status=row.get("order_status"),
                raw_data=row,
                source="pdd.ddk",
            )
            for row in records(body, "order_list")
        ]

    async def get_affiliate_statistics(
        self, day: date, *, period_type: int = 1, page: int = 1, page_size: int = 20
    ) -> list[Object]:
        if period_type not in (1, 2) or page < 1 or page_size < 1:
            raise ValueError("period_type must be 1 or 2 and pagination must be positive")
        body = await self._body(
            "pdd.ddk.statistics.data.query",
            {
                "period_type": period_type,
                "statistics_type": 1,
                "time": day.strftime("%Y-%m-%d"),
                "page": page,
                "page_size": page_size,
            },
        )
        return records(body, "data_list")

    async def get_promotions(
        self, start: datetime, end: datetime, *, page: int = 1, page_size: int = 20
    ) -> list[Object]:
        """Jinbao TMC coupon events. Supply local platform (Beijing) wall times."""
        if start.tzinfo is not None or end.tzinfo is not None or end < start:
            raise ValueError("Pass ordered Beijing local datetimes without tzinfo")
        if page < 1 or not 1 <= page_size <= 50:
            raise ValueError("page must be positive and page_size must be 1..50")
        body = await self._body(
            "pdd.ddk.tmc.activity.list",
            {
                "start_time_lower": start.strftime("%Y-%m-%d %H:%M:%S"),
                "start_time_upper": end.strftime("%Y-%m-%d %H:%M:%S"),
                "page_num": page,
                "page_size": page_size,
            },
        )
        return records(body, "tmc_aty_vo_list")
