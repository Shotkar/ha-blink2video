"""Only the documented read-only status endpoint is permitted."""
import asyncio
from urllib.parse import urlsplit
import aiohttp
from .model import parse_status


class StatusError(Exception):
    pass


class AuthError(StatusError):
    pass


def normalize_url(value):
    value = value.strip().rstrip("/")
    parts = urlsplit(value)
    if (parts.scheme not in ("http", "https") or not parts.hostname or parts.username or parts.password or parts.path or parts.query or parts.fragment):
        raise ValueError("Enter a server base URL only")
    _ = parts.port
    return value


async def fetch_status(session, url, token):
    try:
        async with session.get(url + "/webhook/status", params={"token": token}, allow_redirects=False, timeout=aiohttp.ClientTimeout(total=15)) as response:
            if response.status in (401, 403):
                raise AuthError("Status authentication or trusted host rejected")
            if response.status != 200:
                raise StatusError(f"Status HTTP {response.status}")
            return parse_status(await response.json())
    except (aiohttp.ClientError, asyncio.TimeoutError, ValueError):
        # Never propagate exception URLs containing the webhook secret.
        raise StatusError("Status connection or invalid response") from None
