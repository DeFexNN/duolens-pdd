import os

import pytest

from pinduoduo import AsyncPinduoduoClient


@pytest.mark.integration
@pytest.mark.skipif(
    os.getenv("PDD_LIVE_TEST") != "1", reason="set PDD_LIVE_TEST=1 with official app credentials"
)
async def test_live_signed_clock():
    async with AsyncPinduoduoClient.from_env() as client:
        response = await client.call("pdd.time.get")
    assert "time_get_response" in response
