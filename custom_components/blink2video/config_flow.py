import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_URL
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType
from .api import normalize_url, fetch_status, AuthError, StatusError
from .const import DOMAIN, CONF_TOKEN, CONF_INTERVAL, CONF_STALE, DEFAULT_INTERVAL, DEFAULT_STALE


class Blink2VideoConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                url = normalize_url(user_input[CONF_URL])
                token = user_input[CONF_TOKEN].strip()
                if not token:
                    raise ValueError("Empty token")
                await fetch_status(async_get_clientsession(self.hass), url, token)
            except AuthError:
                errors["base"] = "invalid_auth"
            except StatusError:
                errors["base"] = "cannot_connect"
            except ValueError:
                errors["base"] = "invalid_url"
            else:
                await self.async_set_unique_id(url)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title="Blink2Video", data={**user_input, CONF_URL: url, CONF_TOKEN: token})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required(CONF_URL): str,
            vol.Required(CONF_TOKEN): TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD)),
            vol.Required(CONF_INTERVAL, default=DEFAULT_INTERVAL): vol.All(vol.Coerce(int), vol.Range(min=30, max=3600)),
            vol.Required(CONF_STALE, default=DEFAULT_STALE): vol.All(vol.Coerce(int), vol.Range(min=10, max=10080)),
        }), errors=errors)
