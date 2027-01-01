"""Synthetic command responses. No network access or charging credentials."""

from unittest.mock import MagicMock, patch

import pytest
from homeassistant.exceptions import HomeAssistantError

from custom_components.stark_varg.commands import COMMAND_URL, send_command


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "report,success",
    [
        ({"status": "accepted"}, True),
        ({"ok": False, "status": "done"}, False),
        ({"ok": True, "status": "done", "id": "wrong"}, False),
        ({"accepted": True}, True),
        ({"status": "rejected"}, False),
        ({"status": "pending"}, False),
        ({"status": "accepted", "accepted": False}, False),
        ({"status": "accepted", "id": 123}, False),
        ({"ok": True}, False),
    ],
)
async def test_ack(report, success):
    session = MagicMock()
    for call, data in [(session.post, {"id": 42}), (session.get, report)]:
        response = call.return_value.__aenter__.return_value
        response.status = 200
        response.json.return_value = data
    with patch("custom_components.stark_varg.commands.asyncio.sleep"):
        command = send_command(session, "test", {"kind": "stop"})
        if success:
            await command
        else:
            with pytest.raises(HomeAssistantError):
                await command
    session.post.assert_called_once()
    assert session.post.call_args.args == (COMMAND_URL,)
    assert session.post.call_args.kwargs["allow_redirects"] is False
    assert session.get.call_args.kwargs["params"] == {"id": "42"}
    assert session.get.call_count == (6 if report.get("status") == "pending" else 1)


@pytest.mark.asyncio
async def test_timeout_no_resend():
    session = MagicMock()
    session.post.return_value.__aenter__.side_effect = TimeoutError
    with pytest.raises(HomeAssistantError, match="unknown"):
        await send_command(session, "test", {"kind": "stop"})
    session.post.assert_called_once()
    session.get.assert_not_called()


@pytest.mark.asyncio
async def test_pending_then_motorcycle_failure():
    """A successful status lookup does not imply the bike applied the request."""
    session = MagicMock()
    pending = {"ok": True, "id": "example-command", "status": "pending"}
    failed = {
        **pending,
        "status": "failed",
        "code": "failed",
        "error": "The motorcycle did not accept the settings.",
    }
    for call, replies in [(session.post, [pending]), (session.get, [pending, failed])]:
        response = call.return_value.__aenter__.return_value
        response.status = 200
        response.json.side_effect = replies
    with (
        patch("custom_components.stark_varg.commands.asyncio.sleep"),
        pytest.raises(HomeAssistantError, match="rejected"),
    ):
        await send_command(
            session, "test", {"kind": "set", "power_w": 1200, "limit_pct": 85}
        )
    session.post.assert_called_once()
    assert session.get.call_count == 2
    assert session.get.call_args.kwargs["params"] == {"id": pending["id"]}


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "payload", [{"kind": "set", "power_w": 1200, "limit_pct": 85}, {"kind": "stop"}]
)
async def test_pending_then_done(payload):
    session = MagicMock()
    pending = {"ok": True, "id": "example-command", "status": "pending"}
    for call, replies in [
        (session.post, [pending]),
        (session.get, [pending, {**pending, "status": "done"}]),
    ]:
        response = call.return_value.__aenter__.return_value
        response.status = 200
        response.json.side_effect = replies
    with patch("custom_components.stark_varg.commands.asyncio.sleep"):
        await send_command(session, "test", payload)
    session.post.assert_called_once()
    assert session.post.call_args.kwargs["json"] == payload
    assert session.get.call_count == 2
