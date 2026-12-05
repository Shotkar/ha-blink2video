"""Setup, options and credential recovery without recreating devices."""
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_URL
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import TextSelector, TextSelectorConfig, TextSelectorType

from .api import normalize_url, fetch_status, AuthError, StatusError
from .const import (
    DOMAIN, CONF_TOKEN, CONF_INTERVAL, CONF_STALE, DEFAULT_INTERVAL, DEFAULT_STALE, setting,
)


def token_field():
    return TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))


def options_fields(interval=DEFAULT_INTERVAL, stale=DEFAULT_STALE):
    return {
        vol.Required(CONF_INTERVAL, default=interval): vol.All(vol.Coerce(int), vol.Range(min=30, max=3600)),
        vol.Required(CONF_STALE, default=stale): vol.All(vol.Coerce(int), vol.Range(min=10, max=10080)),
    }


class Blink2VideoConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return BlinkOptionsFlow()

    async def _validate(self, url, token):
        if not token:
            return "invalid_auth"
        try:
            await fetch_status(async_get_clientsession(self.hass), url, token)
        except AuthError:
            return "invalid_auth"
        except StatusError:
            return "cannot_connect"
        return None

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                url = normalize_url(user_input[CONF_URL])
            except ValueError:
                errors["base"] = "invalid_url"
            else:
                token = user_input[CONF_TOKEN].strip()
                error = await self._validate(url, token)
                if error:
                    errors["base"] = error
                else:
                    await self.async_set_unique_id(url)
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title="Blink2Video", data={**user_input, CONF_URL: url, CONF_TOKEN: token}
                    )
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required(CONF_URL): str,
            vol.Required(CONF_TOKEN): token_field(),
            **options_fields(),
        }), errors=errors)

    async def async_step_reauth(self, entry_data):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        entry = self._get_reauth_entry()
        return await self._replace_token(entry, "reauth_confirm", user_input)

    async def async_step_reconfigure(self, user_input=None):
        # The existing URL is our identity: do not silently point existing
        # devices at a different Blink account or bridge.
        entry = self._get_reconfigure_entry()
        return await self._replace_token(entry, "reconfigure", user_input)

    async def _replace_token(self, entry, step, user_input):
        errors = {}
        if user_input is not None:
            token = user_input[CONF_TOKEN].strip()
            error = await self._validate(entry.data[CONF_URL], token)
            if error:
                errors["base"] = error
            else:
                return self.async_update_reload_and_abort(entry, data_updates={CONF_TOKEN: token})
        return self.async_show_form(
            step_id=step, data_schema=vol.Schema({vol.Required(CONF_TOKEN): token_field()}), errors=errors
        )


class BlinkOptionsFlow(config_entries.OptionsFlowWithReload):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        entry = self.config_entry
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(options_fields(
                setting(entry, CONF_INTERVAL, DEFAULT_INTERVAL),
                setting(entry, CONF_STALE, DEFAULT_STALE),
            )),
        )
