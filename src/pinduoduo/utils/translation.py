"""DeepL translation for licensed API accounts."""

import httpx
from pydantic import SecretStr

from ..exceptions import ResponseFormatError


class DeepLTranslationProvider:
    def __init__(self, http: httpx.AsyncClient, key: SecretStr, *, free: bool = False) -> None:
        self._http = http
        self._key = key
        self._host = "api-free.deepl.com" if free else "api.deepl.com"

    async def translate(self, text: str, *, source: str, target: str) -> str:
        response = await self._http.post(
            f"https://{self._host}/v2/translate",
            headers={"Authorization": f"DeepL-Auth-Key {self._key.get_secret_value()}"},
            json={"text": [text], "source_lang": source.upper(), "target_lang": target.upper()},
            follow_redirects=False,
        )
        response.raise_for_status()
        try:
            result = response.json()["translations"][0]["text"]
            if isinstance(result, str):
                return result
        except (ValueError, KeyError, TypeError, IndexError):
            pass
        raise ResponseFormatError("Expected translated text from DeepL")
