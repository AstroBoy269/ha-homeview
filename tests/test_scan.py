"""Tests for finding the HomeView on the network."""

from unittest.mock import AsyncMock, patch

from custom_components.apple_homeview.manager import async_scan_device
from homeassistant.core import HomeAssistant

SCAN = "custom_components.apple_homeview.manager.scan"
ADDRESS = "192.0.2.10"


async def test_scan_asks_known_address_directly(hass: HomeAssistant) -> None:
    """Nothing in shared zeroconf: the known address is queried directly."""
    with patch(SCAN, AsyncMock(side_effect=[[], ["homeview"]])) as scan:
        assert await async_scan_device(hass, ADDRESS, "id") == ["homeview"]
    shared, direct = scan.await_args_list
    assert shared.kwargs["aiozc"] is not None
    assert "aiozc" not in direct.kwargs
    assert direct.kwargs["hosts"] == [ADDRESS]
    assert direct.kwargs["identifier"] == "id"


async def test_scan_found_is_not_repeated(hass: HomeAssistant) -> None:
    """A HomeView shared zeroconf knows is not asked again."""
    with patch(SCAN, AsyncMock(return_value=["homeview"])) as scan:
        assert await async_scan_device(hass, ADDRESS) == ["homeview"]
    assert scan.await_count == 1


async def test_broad_scan_stays_shared(hass: HomeAssistant) -> None:
    """Without an address there is nothing to ask directly."""
    with patch(SCAN, AsyncMock(return_value=[])) as scan:
        assert await async_scan_device(hass) == []
    assert scan.await_count == 1
