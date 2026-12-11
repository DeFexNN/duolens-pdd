"""Authorized seller order reads."""

from decimal import Decimal

from pinduoduo.api import OfficialGroup, required_text
from pinduoduo.exceptions import ProductNotFoundError
from pinduoduo.models import Order


class OrderAPI(OfficialGroup):
    async def get_order(self, order_sn: str) -> Order:
        body = await self._body("pdd.order.information.get", {"order_sn": order_sn})
        row = body.get("order_info")
        if not isinstance(row, dict):
            raise ProductNotFoundError("Order was not returned for this merchant")
        return Order(
            id=required_text(row, "order_sn"),
            status=row.get("order_status"),
            amount=Decimal(str(row["pay_amount"])) if row.get("pay_amount") is not None else None,
            source="pdd.seller",
            raw_data=row,
        )
