"""Read-only VargLink client."""

import asyncio

from aiohttp import ClientError, ClientSession

DOMAIN = "stark_varg"
URL = "https://varglink.com/api/ha/state"


class InvalidAuth(Exception):
    """Key rejected."""


class CannotConnect(Exception):
    """Endpoint unavailable or unexpected response."""


async def fetch(session: ClientSession, key: str) -> dict:
    headers = {
        "Authorization": f"Bearer {key}",
        "User-Agent": "HomeAssistant/StarkVarg",
    }
    try:
        async with asyncio.timeout(15):
            async with session.get(
                URL, headers=headers, allow_redirects=False
            ) as response:
                if response.status == 401:
                    raise InvalidAuth
                if (
                    response.status == 403
                    and response.content_type == "application/json"
                ):
                    raise InvalidAuth
                if response.status != 200:
                    raise CannotConnect
                data = await response.json()
    except (ClientError, TimeoutError, ValueError) as err:
        raise CannotConnect from err
    if not isinstance(data, dict) or data.get("ok") is not True:
        raise CannotConnect
    if not isinstance(data.get("vin"), str) or not data["vin"].strip():
        raise CannotConnect
    return data
