"""Authorization-code flow for the merchant and DDK web consent screens."""

from __future__ import annotations

import hmac
from typing import TYPE_CHECKING, Literal
from urllib.parse import urlencode, urlsplit

from pydantic import BaseModel, ConfigDict, SecretStr, ValidationError

from .exceptions import ConfigurationError, ResponseFormatError

if TYPE_CHECKING:
    from .transport import Transport


class OAuthToken(BaseModel):
    model_config = ConfigDict(hide_input_in_errors=True)
    access_token: SecretStr
    refresh_token: SecretStr | None = None
    expires_in: int | None = None
    expires_at: int | None = None
    refresh_token_expires_in: int | None = None
    refresh_token_expires_at: int | None = None
    scope: list[str] | None = None
    owner_id: str | int | None = None


class OAuth:
    def __init__(self, transport: Transport) -> None:
        self._transport = transport

    def authorization_url(
        self, redirect_uri: str, state: str, *, audience: Literal["seller", "affiliate"] = "seller"
    ) -> str:
        """Use an unpredictable state value stored in the initiating user session."""
        if not self._transport.settings.client_id:
            raise ConfigurationError("PDD_CLIENT_ID is required for OAuth")
        if not state or not urlsplit(redirect_uri).scheme:
            raise ValueError("A redirect URI and nonempty OAuth state are required")
        urls = {
            "seller": "https://fuwu.pinduoduo.com/service-market/auth",
            "affiliate": "https://jinbao.pinduoduo.com/open.html",
        }
        fields = {
            "response_type": "code",
            "client_id": self._transport.settings.client_id,
            "redirect_uri": redirect_uri,
            "state": state,
        }
        return f"{urls[audience]}?{urlencode(fields)}"

    async def exchange_code(self, code: str, *, state: str, expected_state: str) -> OAuthToken:
        if not expected_state or not hmac.compare_digest(state.encode(), expected_state.encode()):
            raise ValueError("OAuth callback state mismatch")
        return await self._token("create", "code", code)

    async def refresh_token(self, refresh_token: str | SecretStr) -> OAuthToken:
        value = (
            refresh_token.get_secret_value()
            if isinstance(refresh_token, SecretStr)
            else refresh_token
        )
        return await self._token("refresh", "refresh_token", value)

    async def _token(self, action: str, field: str, value: str) -> OAuthToken:
        if not value:
            raise ValueError(f"Missing OAuth {field}")
        result = await self._transport.call(f"pdd.pop.auth.token.{action}", {field: value})
        try:
            token = OAuthToken.model_validate(result[f"pop_auth_token_{action}_response"])
            if not token.access_token.get_secret_value():
                raise ValueError("Empty token")
        except (KeyError, ValidationError, ValueError):
            raise ResponseFormatError("Invalid OAuth token response") from None
        self._transport.set_access_token(token.access_token, token.scope)
        return token
