"""Verify authentication, error handling and response validation."""

from unittest.mock import MagicMock

import pytest

from custom_components.stark_varg.api import URL, CannotConnect, InvalidAuth, fetch


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "status,body,error",
    [
        (401, {}, InvalidAuth),
        (403, {}, InvalidAuth),
        (503, {}, CannotConnect),
        (200, {"ok": True}, CannotConnect),
        (200, {"ok": True, "vin": "TEST"}, None),
    ],
)
async def test_fetch(status, body, error):
    session = MagicMock()
    response = session.get.return_value.__aenter__.return_value
    response.status = status
    response.content_type = "application/json"
    response.json.return_value = body
    if error:
        with pytest.raises(error):
            await fetch(session, "example")
    else:
        assert await fetch(session, "example") == body
    args, kwargs = session.get.call_args
    assert args == (URL,)
    assert kwargs["headers"]["Authorization"] == "Bearer example"
    assert not kwargs["allow_redirects"]
