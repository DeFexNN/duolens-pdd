"""Errors exposed by the SDK. Messages are safe to log."""


class PinduoduoError(Exception):
    """Base error for SDK operations."""


class ConfigurationError(PinduoduoError):
    """The operation requires additional client configuration."""


class FeatureNotSupportedError(PinduoduoError):
    """The selected providers cannot implement the requested operation."""


class ProductNotFoundError(PinduoduoError):
    """The provider returned no matching product."""


class ResponseFormatError(PinduoduoError):
    """The server returned an unexpected response shape."""


class TransportError(PinduoduoError):
    """An HTTP request failed. The remote outcome can be unknown for writes."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class APIError(PinduoduoError):
    """The gateway rejected an RPC. Details may contain confidential data."""

    def __init__(self, code: str, details: dict[str, object]) -> None:
        self.code = code
        self.details = details
        # Free-form upstream messages can echo credentials and customer data.
        super().__init__(f"Pinduoduo rejected the request (error code {code})")
