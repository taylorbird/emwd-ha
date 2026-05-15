import logging

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME

from .const import CONF_BROWSERLESS_URL, CONF_METER_ID, DOMAIN
from .scraper import test_connection

_LOGGER = logging.getLogger(__name__)

DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_USERNAME): str,
        vol.Required(CONF_PASSWORD): str,
        vol.Required(CONF_BROWSERLESS_URL, default="ws://browserless:3000"): str,
        vol.Required(CONF_METER_ID): str,
    }
)


class EMWDConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}

        if user_input is not None:
            try:
                success = await test_connection(
                    browserless_url=user_input[CONF_BROWSERLESS_URL],
                    username=user_input[CONF_USERNAME],
                    password=user_input[CONF_PASSWORD],
                )
                if not success:
                    errors["base"] = "invalid_auth"
                else:
                    await self.async_set_unique_id(user_input[CONF_METER_ID])
                    self._abort_if_unique_id_configured()

                    return self.async_create_entry(
                        title=f"EMWD Meter {user_input[CONF_METER_ID]}",
                        data=user_input,
                    )
            except Exception:
                _LOGGER.exception("Error connecting to EMWD")
                errors["base"] = "cannot_connect"

        return self.async_show_form(
            step_id="user",
            data_schema=DATA_SCHEMA,
            errors=errors,
        )
