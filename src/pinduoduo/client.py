"""Synchronous facade. One event loop per client retains connection pools across calls."""

from __future__ import annotations

import asyncio
import threading
from collections.abc import Callable, Collection, Coroutine, Mapping
from functools import wraps
from types import TracebackType
from typing import Any, Concatenate, Literal, ParamSpec, Self, TypeVar

import httpx
from pydantic import SecretStr

from .api.images import ImageInput
from .async_client import AsyncPinduoduoClient
from .auth import OAuthToken
from .config import Settings
from .exceptions import ConfigurationError
from .models import Product
from .providers.base import CatalogProvider
from .providers.image_search import ImageSearchProvider

T = TypeVar("T")


P = ParamSpec("P")


def _sync(
    operation: Callable[Concatenate[AsyncPinduoduoClient, P], Coroutine[Any, Any, T]],
) -> Callable[Concatenate[PinduoduoClient, P], T]:
    @wraps(operation)
    def invoke(client: PinduoduoClient, /, *args: P.args, **kwargs: P.kwargs) -> T:
        return client._run(lambda: operation(client._async, *args, **kwargs))

    return invoke


class SyncWrites:
    def __init__(self, client: PinduoduoClient) -> None:
        self._client = client

    def call(self, method: str, params: Mapping[str, Any] | None = None) -> dict[str, Any]:
        return self._client._run(lambda: self._client._async.writes.call(method, params))

    def generate_affiliate_link(
        self, goods_sign: str, *, pid: str | None = None, search_id: str | None = None
    ) -> dict[str, Any]:
        return self._client._run(
            lambda: self._client._async.writes.generate_affiliate_link(
                goods_sign, pid=pid, search_id=search_id
            )
        )


class SyncOAuth:
    def __init__(self, client: PinduoduoClient) -> None:
        self._client = client

    def authorization_url(
        self, redirect_uri: str, state: str, *, audience: Literal["seller", "affiliate"] = "seller"
    ) -> str:
        return self._client._async.oauth.authorization_url(redirect_uri, state, audience=audience)

    def exchange_code(self, code: str, *, state: str, expected_state: str) -> OAuthToken:
        return self._client._run(
            lambda: self._client._async.oauth.exchange_code(
                code, state=state, expected_state=expected_state
            )
        )

    def refresh_token(self, refresh_token: str | SecretStr) -> OAuthToken:
        return self._client._run(lambda: self._client._async.oauth.refresh_token(refresh_token))


class PinduoduoClient:
    def __init__(
        self,
        settings: Settings | None = None,
        *,
        http_client: httpx.AsyncClient | None = None,
        image_provider: ImageSearchProvider | None = None,
        catalog_provider: CatalogProvider | None = None,
        granted_scopes: Collection[str] | None = None,
    ) -> None:
        self._async = AsyncPinduoduoClient(
            settings,
            http_client=http_client,
            image_provider=image_provider,
            catalog_provider=catalog_provider,
            granted_scopes=granted_scopes,
        )
        self.settings = self._async.settings
        self._runner = asyncio.Runner()
        self._owner = threading.get_ident()
        self._closed = False
        self.oauth = SyncOAuth(self)
        self.writes = SyncWrites(self)

    @classmethod
    def from_env(cls) -> Self:
        return cls(Settings())

    def _check_context(self) -> None:
        if self._closed:
            raise ConfigurationError("Client is closed")
        if threading.get_ident() != self._owner:
            raise ConfigurationError("Create a sync client in each calling thread")
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return
        raise ConfigurationError("Use AsyncPinduoduoClient inside a running event loop")

    def _run(self, operation: Callable[[], Coroutine[Any, Any, T]]) -> T:
        self._check_context()
        return self._runner.run(operation())

    def __enter__(self) -> Self:
        self._check_context()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()

    def close(self) -> None:
        if self._closed:
            return
        self._check_context()
        try:
            self._run(self._async.aclose)
        finally:
            self._closed = True
            self._runner.close()

    def capabilities(self) -> dict[str, Any]:
        return self._async.capabilities()

    def call(
        self, method: str, params: Mapping[str, Any] | None = None, *, allow_write: bool = False
    ) -> dict[str, Any]:
        return self._run(lambda: self._async.call(method, params, allow_write=allow_write))

    def search_by_image(
        self, image: ImageInput, *, limit: int = 30, **filters: Any
    ) -> list[Product]:
        return self._run(lambda: self._async.search_by_image(image, limit=limit, **filters))

    def search_by_image_url(self, url: str, *, limit: int = 30, **filters: Any) -> list[Product]:
        return self._run(lambda: self._async.search_by_image_url(url, limit=limit, **filters))

    search_by_text = _sync(AsyncPinduoduoClient.search_by_text)
    search_by_model = _sync(AsyncPinduoduoClient.search_by_model)
    search_by_brand = _sync(AsyncPinduoduoClient.search_by_brand)
    search_by_category = _sync(AsyncPinduoduoClient.search_by_category)
    search_by_barcode = _sync(AsyncPinduoduoClient.search_by_barcode)
    search_by_url = _sync(AsyncPinduoduoClient.search_by_url)
    search_similar = _sync(AsyncPinduoduoClient.search_similar)
    get_recommended_products = _sync(AsyncPinduoduoClient.get_recommended_products)
    get_trending_products = _sync(AsyncPinduoduoClient.get_trending_products)
    get_product_details = _sync(AsyncPinduoduoClient.get_product_details)
    get_product = _sync(AsyncPinduoduoClient.get_product)
    get_seller_product = _sync(AsyncPinduoduoClient.get_seller_product)
    get_product_images = _sync(AsyncPinduoduoClient.get_product_images)
    get_product_description = _sync(AsyncPinduoduoClient.get_product_description)
    get_product_skus = _sync(AsyncPinduoduoClient.get_product_skus)
    get_product_variants = _sync(AsyncPinduoduoClient.get_product_variants)
    get_product_specs = _sync(AsyncPinduoduoClient.get_product_specs)
    get_product_price = _sync(AsyncPinduoduoClient.get_product_price)
    get_product_stock = _sync(AsyncPinduoduoClient.get_product_stock)
    get_product_reviews = _sync(AsyncPinduoduoClient.get_product_reviews)
    get_product_sales = _sync(AsyncPinduoduoClient.get_product_sales)
    get_product_shipping = _sync(AsyncPinduoduoClient.get_product_shipping)
    get_product_coupons = _sync(AsyncPinduoduoClient.get_product_coupons)
    get_product_discounts = _sync(AsyncPinduoduoClient.get_product_discounts)
    get_product_url = _sync(AsyncPinduoduoClient.get_product_url)
    get_products_batch = _sync(AsyncPinduoduoClient.get_products_batch)
    get_commission = _sync(AsyncPinduoduoClient.get_commission)
    get_shop = _sync(AsyncPinduoduoClient.get_shop)
    get_shop_details = _sync(AsyncPinduoduoClient.get_shop_details)
    get_shop_products = _sync(AsyncPinduoduoClient.get_shop_products)
    get_shop_rating = _sync(AsyncPinduoduoClient.get_shop_rating)
    get_shop_reviews = _sync(AsyncPinduoduoClient.get_shop_reviews)
    search_shops = _sync(AsyncPinduoduoClient.search_shops)
    get_categories = _sync(AsyncPinduoduoClient.get_categories)
    get_subcategories = _sync(AsyncPinduoduoClient.get_subcategories)
    get_category_tree = _sync(AsyncPinduoduoClient.get_category_tree)
    get_category_attributes = _sync(AsyncPinduoduoClient.get_category_attributes)
    get_brands = _sync(AsyncPinduoduoClient.get_brands)
    get_affiliate_orders = _sync(AsyncPinduoduoClient.get_affiliate_orders)
    get_affiliate_statistics = _sync(AsyncPinduoduoClient.get_affiliate_statistics)
    get_promotions = _sync(AsyncPinduoduoClient.get_promotions)
    get_order = _sync(AsyncPinduoduoClient.get_order)
    get_logistics_companies = _sync(AsyncPinduoduoClient.get_logistics_companies)
