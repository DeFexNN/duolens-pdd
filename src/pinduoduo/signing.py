"""Pinduoduo POP signature over UTF-8 wire values before form encoding."""

import hashlib
import json
import math
from collections.abc import Mapping
from decimal import Decimal


def encode_value(value: object) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, Decimal) and value.is_finite():
        return format(value, "f")
    if isinstance(value, float) and math.isfinite(value):
        return str(value)
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    raise ValueError(f"Unsupported request parameter type {type(value).__name__}")


def sign(params: Mapping[str, str], secret: str) -> str:
    """Return uppercase MD5 of secret + sorted non-empty key/value pairs + secret."""
    parts = [secret]
    for key in sorted(params):
        if key != "sign" and params[key] != "":
            parts.extend((key, params[key]))
    parts.append(secret)
    return hashlib.md5("".join(parts).encode("utf-8"), usedforsecurity=False).hexdigest().upper()
