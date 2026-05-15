import logging
from datetime import date, timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CONF_BROWSERLESS_URL,
    CONF_METER_ID,
    CONF_PASSWORD,
    CONF_USERNAME,
    DEFAULT_SCAN_INTERVAL_HOURS,
    DOMAIN,
)
from .scraper import fetch_hourly_data

_LOGGER = logging.getLogger(__name__)


class EMWDCoordinator(DataUpdateCoordinator):
    def __init__(self, hass: HomeAssistant, config: dict) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(hours=DEFAULT_SCAN_INTERVAL_HOURS),
        )
        self._browserless_url = config[CONF_BROWSERLESS_URL]
        self._username = config[CONF_USERNAME]
        self._password = config[CONF_PASSWORD]
        self._meter_id = config[CONF_METER_ID]

    async def _async_update_data(self) -> dict:
        today = date.today()
        try:
            data = await fetch_hourly_data(
                browserless_url=self._browserless_url,
                username=self._username,
                password=self._password,
                meter_id=self._meter_id,
                target_date=today,
            )
        except Exception as err:
            raise UpdateFailed(f"Failed to fetch EMWD data: {err}") from err

        if data is None:
            raise UpdateFailed("No data returned from EMWD portal")

        return {
            "date": today.isoformat(),
            "categories": data.get("categories", []),
            "usage": data.get("usage", []),
            "cumulative": data.get("cumulative", []),
        }
