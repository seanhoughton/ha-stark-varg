"""Submit a command once and wait for explicit bike acknowledgement."""

import asyncio

from aiohttp import ClientError
from homeassistant.exceptions import HomeAssistantError

COMMAND_URL = "https://varglink.com/api/ha/command"
UNKNOWN = "Charging outcome unknown. Check VargLink before issuing another command."


async def _read(response):
    if response.status in (401, 403):
        raise HomeAssistantError(
            "VargLink denied access. Check key permissions and app read-only mode."
        )
    if not 200 <= response.status < 300:
        raise HomeAssistantError(UNKNOWN)
    result = await response.json()
    if not isinstance(result, dict):
        raise HomeAssistantError(UNKNOWN)
    if result.get("ok") is False:
        raise HomeAssistantError(
            "VargLink refused the request. Check the bike in VargLink."
        )
    return result


async def send_command(session, key, payload):
    """Never retry POST, including on timeout. A queue ID is not acceptance."""
    options = {
        "headers": {
            "Authorization": f"Bearer {key}",
            "User-Agent": "HomeAssistant/StarkVarg",
        },
        "allow_redirects": False,
    }
    try:
        async with asyncio.timeout(30):
            async with session.post(COMMAND_URL, json=payload, **options) as response:
                command_id = (await _read(response)).get("id")
            if type(command_id) not in (str, int) or not str(command_id).strip():
                raise HomeAssistantError(UNKNOWN)
            for _ in range(6):
                await asyncio.sleep(3)
                async with session.get(
                    COMMAND_URL, params={"id": str(command_id)}, **options
                ) as response:
                    report = await _read(response)
                if "id" in report and str(report["id"]) != str(command_id):
                    raise HomeAssistantError(UNKNOWN)
                status = report.get("status")
                if (
                    status
                    in ("failed", "rejected", "expired", "error", "denied", "cancelled")
                    or report.get("accepted") is False
                ):
                    raise HomeAssistantError(
                        "Charging command rejected or expired. Check VargLink."
                    )
                if status in ("done", "accepted") or (
                    status is None and report.get("accepted") is True
                ):
                    return
                if status not in ("pending", "queued", "sent", "processing"):
                    break
    except (TimeoutError, ClientError, ValueError) as exc:
        raise HomeAssistantError(UNKNOWN) from exc
    raise HomeAssistantError(UNKNOWN)
