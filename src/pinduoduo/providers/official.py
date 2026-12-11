"""Typed read-only operations using the signed Pinduoduo Open Platform router."""

from pinduoduo.api.affiliate import AffiliateAPI
from pinduoduo.api.categories import CategoryAPI
from pinduoduo.api.logistics import LogisticsAPI
from pinduoduo.api.orders import OrderAPI
from pinduoduo.api.search import SearchAPI
from pinduoduo.api.shops import ShopAPI


class OfficialAPI(SearchAPI, ShopAPI, CategoryAPI, AffiliateAPI, OrderAPI, LogisticsAPI):
    """Pass a read-only RPC callable and an optional affiliate promotion position ID."""
