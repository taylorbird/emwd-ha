# EMWD Water Usage - Home Assistant Custom Integration

## Overview

A Home Assistant custom integration that scrapes hourly water usage data from the Eastern Municipal Water District (EMWD) customer portal using Playwright connected to a Browserless container.

## Site Details

### Login

- **URL**: `https://myaccount.emwd.org/app/login.jsp`
- **Form POST** to `https://myaccount.emwd.org/app/capricorn?para=index`
- **Method**: POST
- **Form ID**: `login-form`
- **Fields**:
  - `accessCode` (username) — input id: `accessCode`
  - `password` — input id: `password`
  - `jspCSRFToken` (hidden, must be extracted from form before POST)
  - `rememberMyAccountNumber` (checkbox, optional)
  - `nextPara` (hidden)
  - `nextPara_attr1` (hidden)

### Account Selection

After login, the portal shows account selection. The user's account:
- Account name: **Charentes**
- Account number: **500087637**
- Address: 33103 CHARENTES CT, WINCHESTER, CA 92596

### Navigation to Smart Meter Data

1. After login, land on account index page at `/app/capricorn?para=index`
2. Click "Smart Meter" in left nav sidebar
3. The Smart Meter page has tabs: "Water Budget" and "Water"
4. Under "Water" tab, there are sub-tabs: "Daily Usage" and "Hourly Usage"
5. The hourly chart is loaded inside an **iframe** with id `iframe-WATBUDFCV2`

### Hourly Data Endpoint

The iframe loads:
```
https://myaccount.emwd.org/app/capricorn?para=smartMeterConsum
  &type=hourly
  &inquiryType=water
  &day=YYYY-MM-DD
  &fromDate=YYYY-MM-DD
  &toDate=YYYY-MM-DD
  &tab=WATSMCON
  &selectedMeterId=400027755
  &selectedRegisterNumber=
```

This returns a full HTML page with embedded Highcharts.

### Data Extraction

The hourly chart uses **Highcharts** inside the iframe. Data is extractable via JavaScript:

```javascript
var iframe = document.getElementById('iframe-WATBUDFCV2');
var iframeCharts = iframe.contentWindow.Highcharts;
var chart = iframeCharts.charts.filter(c => c)[0];
var data = {
  title: chart.title.textStr,
  subtitle: chart.subtitle.textStr,  // e.g. "For May 12, 2026"
  categories: chart.xAxis[0].categories,  // 24 hourly labels
  usage: chart.series[0].data.map(p => p.y),  // hourly usage in CF
  cumulative: chart.series[1].data.map(p => p.y)  // cumulative CF
};
```

### Data Format

- **24 hourly readings** per day
- **Unit**: Cubic Feet (CF)
- **Conversion**: 1 CF = 7.48 gallons
- **Categories**: `["12:00 am - 1:00 am", "1:00 am - 2:00 am", ..., "11:00 pm - 12:00 am"]`
- **Series**:
  - `Usage` (index 0): hourly consumption in CF
  - `Cumulative Usage` (index 1): running total for the day
  - `My Events` (index 2): user-defined events (ignore)

### Example Data

```json
{
  "subtitle": "For May 12, 2026",
  "usage": [2,3,3,3,3,5,11,1,0,1,0,0,0,1,0,0,2,5,1,7,0,2,0,0],
  "cumulative": [2,5,8,11,14,19,30,31,31,32,32,32,32,33,33,33,35,40,41,48,48,50,50,50]
}
```

## Architecture

### Approach: Playwright via CDP to Browserless

- Use `playwright` async API to connect to Browserless v2 container
- Browserless connection: `ws://browserless.thebirds.casa?token=TOKEN`
- Full browser automation handles login, navigation, JS evaluation
- Resilient to minor site changes

### HA Integration Structure

```
custom_components/emwd_water/
  __init__.py          # Integration setup, coordinator
  manifest.json        # Integration metadata, dependencies
  config_flow.py       # UI-based configuration
  const.py             # Constants
  sensor.py            # Sensor entities
  coordinator.py       # DataUpdateCoordinator for polling
  scraper.py           # Playwright scraping logic (isolated)
  strings.json         # UI strings
  translations/
    en.json            # English translations
```

### Sensors

| Sensor | Unit | Description |
|--------|------|-------------|
| `sensor.emwd_current_hour_usage` | CF | Usage for the most recent completed hour |
| `sensor.emwd_current_hour_usage_gallons` | gal | Same in gallons |
| `sensor.emwd_daily_usage` | CF | Cumulative usage for today |
| `sensor.emwd_daily_usage_gallons` | gal | Same in gallons |

All sensors include attributes with the full 24-hour breakdown.

### Config Flow

User provides:
- EMWD Username
- EMWD Password
- Browserless WebSocket URL (e.g. `ws://browserless.thebirds.casa?token=...`)
- Meter ID (default: auto-detect, or manual entry)

### Polling

- Uses HA's `DataUpdateCoordinator`
- Default scan interval: **1 hour**
- Fetches yesterday's complete data + today's partial data
- Each poll: opens browser, logs in, extracts data, closes browser

### Error Handling

- Login failure: log error, retry next interval
- Browserless unavailable: log error, retry next interval
- No data for date: return last known state
- Session/timeout: Playwright handles via Browserless timeout config
