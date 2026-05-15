# EMWD Water - Home Assistant Custom Integration

## Project

Home Assistant custom integration that scrapes hourly water usage from the EMWD (Eastern Municipal Water District) portal using Playwright + Browserless.

## Design

Full design doc at `docs/design.md` — contains all site details, login flow, data extraction methods, and architecture decisions.

## Tech Stack

- Python 3.12+
- Home Assistant custom component
- Playwright (async) connecting to Browserless v2 via CDP
- Browserless container at `ws://browserless.thebirds.casa`

## Structure

```
custom_components/emwd_water/
  __init__.py          # Integration setup
  manifest.json        # Metadata + dependencies
  config_flow.py       # UI configuration
  const.py             # Constants
  sensor.py            # Sensor entities
  coordinator.py       # DataUpdateCoordinator
  scraper.py           # Playwright scraping (isolated)
  strings.json         # UI strings
  translations/en.json # English translations
```

## Key Decisions

- Playwright via CDP (not raw HTTP) for resilience
- DataUpdateCoordinator for hourly polling
- Config flow (not YAML) for setup
- Data units: CF primary, gallons derived (1 CF = 7.48 gal)

## Commands

```bash
# Validate with hass (if available)
python -m pytest tests/

# Install playwright browsers (for local dev only - not needed with Browserless)
playwright install chromium
```
