"""The Taptap Solar Monitor integration."""
from __future__ import annotations

import logging
from datetime import timedelta

import aiohttp
import async_timeout
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT, CONF_SCAN_INTERVAL, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Taptap from a config entry."""
    host = entry.data[CONF_HOST]
    port = entry.data[CONF_PORT]
    scan_interval = entry.data.get(CONF_SCAN_INTERVAL, 30)

    coordinator = TaptapDataUpdateCoordinator(
        hass, host, port, timedelta(seconds=scan_interval)
    )

    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)

    return unload_ok


class TaptapDataUpdateCoordinator(DataUpdateCoordinator):
    """Class to manage fetching Taptap data from API."""

    def __init__(
        self,
        hass: HomeAssistant,
        host: str,
        port: int,
        update_interval: timedelta,
    ) -> None:
        """Initialize."""
        self.host = host
        self.port = port
        self.base_url = f"http://{host}:{port}"
        self.session = async_get_clientsession(hass)

        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=update_interval,
        )

    async def _async_update_data(self):
        """Fetch data from API endpoint."""
        try:
            async with async_timeout.timeout(10):
                # Fetch devices
                devices_url = f"{self.base_url}/api/devices"
                async with self.session.get(devices_url) as response:
                    if response.status != 200:
                        raise UpdateFailed(
                            f"Error fetching data: {response.status}"
                        )
                    devices = await response.json()

                # Fetch node table
                nodetable_url = f"{self.base_url}/api/nodetable"
                async with self.session.get(nodetable_url) as response:
                    if response.status != 200:
                        _LOGGER.warning("Failed to fetch node table")
                        nodetable = []
                    else:
                        nodetable = await response.json()

                # Fetch last sync
                lastsync_url = f"{self.base_url}/api/lastsync"
                async with self.session.get(lastsync_url) as response:
                    if response.status != 200:
                        last_sync = None
                    else:
                        last_sync = await response.json()

                return {
                    "devices": devices,
                    "nodetable": nodetable,
                    "last_sync": last_sync,
                }

        except aiohttp.ClientError as err:
            raise UpdateFailed(f"Error communicating with API: {err}") from err
        except Exception as err:
            raise UpdateFailed(f"Unexpected error: {err}") from err
