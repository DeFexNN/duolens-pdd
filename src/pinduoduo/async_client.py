from __future__ import annotations

import inspect
from collections.abc import Callable, Collection, Coroutine, Mapping
from functools import lru_cache, wraps
from types import TracebackType
from typing import Any, Concatenate, ParamSpec, Self, TypeVar, cast, get_type_hints

import httpx
from pydantic import TypeAdapter

from .api.gateway import CATALOG, Writes
from .api.images import ImageAPI, ImageInput
from .auth import OAuth
from .config import Settings
from .exceptions import ConfigurationError, FeatureNotSupportedError
from .models import Product
from .providers.base import CatalogProvider
from .providers.image_search import ImageSearchProvider, OTAPIImageSearchProvider, S3ImagePublisher
from .providers.official import OfficialAPI
from .transport import Transport


@lru_cache(maxsize=128)
def _return_adapter(name: str) -> TypeAdapter[Any]:
    return TypeAdapter(get_type_hints(getattr(OfficialAPI, name))["return"])


P = ParamSpec("P")
T = TypeVar("T")


def _catalog_read(
    operation: Callable[Concatenate[OfficialAPI, P], Coroutine[Any, Any, T]],
) -> Callable[Concatenate[AsyncPinduoduoClient, P], Coroutine[Any, Any, T]]:
    """Preserve each official operation's signature and validate alternate provider results."""

    @wraps(operation)
    async def read(client: AsyncPinduoduoClient, /, *args: P.args, **kwargs: P.kwargs) -> T:
        client._ensure_open()
        provider = client._catalog
        if provider is not None and operation.__name__ in provider.features:
            arguments = inspect.signature(operation).bind(client._official, *args, **kwargs)
            arguments.apply_defaults()
            arguments.arguments.pop("self")
            value = await provider.lookup(operation.__name__, arguments.arguments)
            return cast(T, _return_adapter(operation.__name__).validate_python(value))
        return await operation(client._official, *args, **kwargs)

    return read


class AsyncPinduoduoClient:
    def __init__(
        self,
        settings: Settings | None = None,
        *,
        http_client: httpx.AsyncClient | None = None,
        image_provider: ImageSearchProvider | None = None,
        catalog_provider: CatalogProvider | None = None,
        granted_scopes: Collection[str] | None = None,
    ) -> None:
        self.settings = settings or Settings()
        self._catalog = catalog_provider
        if granted_scopes is None and self.settings.granted_scopes:
            granted_scopes = self.settings.granted_scopes.split()
        self._grants = None if granted_scopes is None else frozenset(granted_scopes)
        self._owned_image: OTAPIImageSearchProvider | None = None
        if image_provider is None and self.settings.image_search_provider:
            if self.settings.image_search_provider.lower() != "otapi":
                raise ConfigurationError("Supported PDD_IMAGE_SEARCH_PROVIDER value is otapi")
            key = self.settings.image_search_api_key
            if not key:
                raise ConfigurationError("PDD_IMAGE_SEARCH_API_KEY is required for OTAPI")
            bucket = self.settings.image_upload_bucket
            self._owned_image = OTAPIImageSearchProvider(
                api_key=key.get_secret_value(),
                base_url=self.settings.image_search_base_url,
                timeout=self.settings.timeout,
                publisher=S3ImagePublisher(bucket) if bucket else None,
            )
            image_provider = self._owned_image
        self._images = ImageAPI(image_provider)
        self._image_available = image_provider is not None
        self._transport = Transport(self.settings, http_client=http_client)
        self._official = OfficialAPI(self.call, pid=self.settings.pid)
        self.oauth = OAuth(self._transport)
        self.writes = Writes(self._transport)
        self._closed = False

    @classmethod
    def from_env(cls) -> Self:
        return cls(Settings())

    async def __aenter__(self) -> Self:
        self._ensure_open()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            if self._owned_image:
                await self._owned_image.aclose()
        finally:
            await self._transport.aclose()

    def _ensure_open(self) -> None:
        if self._closed:
            raise ConfigurationError("Client is closed")

    async def call(
        self, method: str, params: Mapping[str, Any] | None = None, *, allow_write: bool = False
    ) -> dict[str, Any]:
        self._ensure_open()
        if allow_write:
            return await self.writes.call(method, params)
        entry = CATALOG.get(method)
        if not entry or not entry["read_only"]:
            raise FeatureNotSupportedError(
                "Use client.writes.call for an unclassified or mutating RPC"
            )
        return await self._transport.call(method, dict(params or {}), read_only=True)

    def capabilities(self) -> dict[str, Any]:
        token_scopes = self._transport.token_scopes
        grants = self._grants if token_scopes is None else token_scopes
        configured = bool(self.settings.client_id and self.settings.client_secret)
        return {
            "official_credentials": configured,
            "oauth_token": self._transport.has_access_token,
            "affiliate_pid": bool(self.settings.pid),
            "global_image_search": self._image_available,
            "catalog_provider_features": sorted(self._catalog.features) if self._catalog else [],
            "permission_source": "oauth-response"
            if token_scopes is not None
            else "caller-supplied"
            if grants is not None
            else "unverified",
            "methods": {
                name: (
                    "missing credentials"
                    if not configured
                    else "grant unknown"
                    if grants is None
                    else "granted"
                    if entry["scope"] in grants
                    else "outside supplied grants"
                )
                for name, entry in CATALOG.items()
            },
        }

    async def search_by_image(
        self, image: ImageInput, *, limit: int = 30, **filters: Any
    ) -> list[Product]:
        self._ensure_open()
        return await self._images.search_by_image(image, limit=limit, **filters)

    async def search_by_image_url(
        self, url: str, *, limit: int = 30, **filters: Any
    ) -> list[Product]:
        self._ensure_open()
        return await self._images.search_by_image_url(url, limit=limit, **filters)

    search_by_text = _catalog_read(OfficialAPI.search_by_text)
    search_by_model = _catalog_read(OfficialAPI.search_by_model)
    search_by_brand = _catalog_read(OfficialAPI.search_by_brand)
    search_by_category = _catalog_read(OfficialAPI.search_by_category)
    search_by_barcode = _catalog_read(OfficialAPI.search_by_barcode)
    search_by_url = _catalog_read(OfficialAPI.search_by_url)
    search_similar = _catalog_read(OfficialAPI.search_similar)
    get_recommended_products = _catalog_read(OfficialAPI.get_recommended_products)
    get_trending_products = _catalog_read(OfficialAPI.get_trending_products)
    get_product_details = _catalog_read(OfficialAPI.get_product_details)
    get_product = _catalog_read(OfficialAPI.get_product)
    get_seller_product = _catalog_read(OfficialAPI.get_seller_product)
    get_product_images = _catalog_read(OfficialAPI.get_product_images)
    get_product_description = _catalog_read(OfficialAPI.get_product_description)
    get_product_skus = _catalog_read(OfficialAPI.get_product_skus)
    get_product_variants = _catalog_read(OfficialAPI.get_product_variants)
    get_product_specs = _catalog_read(OfficialAPI.get_product_specs)
    get_product_price = _catalog_read(OfficialAPI.get_product_price)
    get_product_stock = _catalog_read(OfficialAPI.get_product_stock)
    get_product_reviews = _catalog_read(OfficialAPI.get_product_reviews)
    get_product_sales = _catalog_read(OfficialAPI.get_product_sales)
    get_product_shipping = _catalog_read(OfficialAPI.get_product_shipping)
    get_product_coupons = _catalog_read(OfficialAPI.get_product_coupons)
    get_product_discounts = _catalog_read(OfficialAPI.get_product_discounts)
    get_product_url = _catalog_read(OfficialAPI.get_product_url)
    get_products_batch = _catalog_read(OfficialAPI.get_products_batch)
    get_commission = _catalog_read(OfficialAPI.get_commission)
    get_shop = _catalog_read(OfficialAPI.get_shop)
    get_shop_details = _catalog_read(OfficialAPI.get_shop_details)
    get_shop_products = _catalog_read(OfficialAPI.get_shop_products)
    get_shop_rating = _catalog_read(OfficialAPI.get_shop_rating)
    get_shop_reviews = _catalog_read(OfficialAPI.get_shop_reviews)
    search_shops = _catalog_read(OfficialAPI.search_shops)
    get_categories = _catalog_read(OfficialAPI.get_categories)
    get_subcategories = _catalog_read(OfficialAPI.get_subcategories)
    get_category_tree = _catalog_read(OfficialAPI.get_category_tree)
    get_category_attributes = _catalog_read(OfficialAPI.get_category_attributes)
    get_brands = _catalog_read(OfficialAPI.get_brands)
    get_affiliate_orders = _catalog_read(OfficialAPI.get_affiliate_orders)
    get_affiliate_statistics = _catalog_read(OfficialAPI.get_affiliate_statistics)
    get_promotions = _catalog_read(OfficialAPI.get_promotions)
    get_order = _catalog_read(OfficialAPI.get_order)
    get_logistics_companies = _catalog_read(OfficialAPI.get_logistics_companies)
