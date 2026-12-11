"""A licensed alternate catalog may implement selected high-level read operations."""

from collections.abc import Collection, Mapping
from typing import Protocol


class CatalogProvider(Protocol):
    @property
    def features(self) -> Collection[str]: ...

    async def lookup(self, feature: str, arguments: Mapping[str, object]) -> object:
        """Return the documented Python result or equivalent Pydantic-compatible data."""
        ...
