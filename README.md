# EMWD Water Usage

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)

A Home Assistant custom integration that monitors hourly water usage from your [Eastern Municipal Water District (EMWD)](https://www.emwd.org/) smart meter.

## Requirements

- An EMWD MyAccount login with smart meter access
- A [Browserless](https://www.browserless.io/) container (v2) accessible from your HA instance

## Installation

### HACS (Recommended)

1. Add this repository as a custom repository in HACS
2. Search for "EMWD Water Usage" and install
3. Restart Home Assistant

### Manual

Copy the `custom_components/emwd_water` folder into your Home Assistant `custom_components` directory and restart.

## Configuration

1. Go to **Settings > Devices & Services > Add Integration**
2. Search for **EMWD Water Usage**
3. Enter your credentials:
   - **EMWD Username** — your MyAccount login
   - **EMWD Password**
   - **Browserless WebSocket URL** — e.g. `ws://browserless:3000?token=YOUR_TOKEN`
   - **Meter ID** — found on the Smart Meter page of your EMWD MyAccount portal

## Sensors

| Sensor | Unit | Description |
|--------|------|-------------|
| Current Hour Usage | ft³ | Water used in the most recent completed hour |
| Current Hour Usage Gallons | gal | Same in gallons |
| Daily Usage | ft³ | Cumulative usage for today |
| Daily Usage Gallons | gal | Same in gallons |

All sensors include a `hourly_breakdown` attribute with the full 24-hour data.

## Finding Your Meter ID

1. Log into [myaccount.emwd.org](https://myaccount.emwd.org)
2. Click **Smart Meter** in the left sidebar
3. Your meter ID appears in the page URL as `selectedMeterId=XXXXXXXX`

## How It Works

The integration uses [Playwright](https://playwright.dev/) to connect to your Browserless container, log into the EMWD portal, and extract hourly usage data from the Smart Meter page. Data is polled once per hour.

## Data Units

EMWD measures water in cubic feet (CF):
- 1 CF = 7.48 gallons
- 100 CF = 1 billing unit = 748 gallons
