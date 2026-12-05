from datetime import timedelta
from homeassistant.const import CONF_URL, Platform
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from .api import fetch_status, StatusError, AuthError
from homeassistant.exceptions import ConfigEntryAuthFailed
from .const import DOMAIN, CONF_TOKEN, CONF_INTERVAL, DEFAULT_INTERVAL, setting
import logging

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]


async def async_setup_entry(hass, entry):
    async def update():
        try:
            return await fetch_status(async_get_clientsession(hass), entry.data[CONF_URL], entry.data[CONF_TOKEN])
        except AuthError:
            raise ConfigEntryAuthFailed("Webhook secret or trusted host rejected") from None
        except StatusError as err:
            raise UpdateFailed(str(err)) from None
    coordinator = DataUpdateCoordinator(hass, logging.getLogger(__name__), name=DOMAIN, config_entry=entry, update_method=update, update_interval=timedelta(seconds=setting(entry, CONF_INTERVAL, DEFAULT_INTERVAL)))
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
