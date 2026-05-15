import logging
from datetime import date, timedelta

from playwright.async_api import async_playwright

from .const import DATA_URL_TEMPLATE, LOGIN_URL

_LOGGER = logging.getLogger(__name__)

EXTRACT_CHART_JS = """() => {
    if (typeof Highcharts === 'undefined') return null;
    var charts = Highcharts.charts.filter(c => c);
    if (!charts.length) return null;
    var chart = charts[0];
    return {
        date: chart.subtitle ? chart.subtitle.textStr.trim() : null,
        categories: chart.xAxis[0].categories || [],
        usage: chart.series[0] ? chart.series[0].data.map(p => p.y) : [],
        cumulative: chart.series[1] ? chart.series[1].data.map(p => p.y) : []
    };
}"""


async def fetch_hourly_data(
    browserless_url: str,
    username: str,
    password: str,
    meter_id: str,
    target_date: date | None = None,
) -> dict | None:
    if target_date is None:
        target_date = date.today()

    day_str = target_date.isoformat()
    from_date_str = (target_date - timedelta(days=30)).isoformat()
    to_date_str = target_date.isoformat()

    data_url = DATA_URL_TEMPLATE.format(
        day=day_str,
        from_date=from_date_str,
        to_date=to_date_str,
        meter_id=meter_id,
    )

    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(browserless_url)
        try:
            context = browser.contexts[0] if browser.contexts else await browser.new_context()
            page = await context.new_page()

            _LOGGER.debug("Navigating to EMWD login page")
            await page.goto(LOGIN_URL, wait_until="networkidle", timeout=30000)

            await page.fill("#accessCode", username)
            await page.fill("#password", password)
            await page.click("#login_btn")

            _LOGGER.debug("Waiting for login redirect")
            await page.wait_for_url(
                "**/capricorn*", timeout=30000
            )

            _LOGGER.debug("Navigating to hourly data for %s", day_str)
            await page.goto(data_url, wait_until="networkidle", timeout=30000)

            _LOGGER.debug("Waiting for Highcharts to render")
            await page.wait_for_function(
                "typeof Highcharts !== 'undefined' && Highcharts.charts.filter(c => c).length > 0",
                timeout=15000,
            )

            data = await page.evaluate(EXTRACT_CHART_JS)
            _LOGGER.debug("Extracted data: %s", data)
            return data

        finally:
            await browser.close()


async def test_connection(
    browserless_url: str, username: str, password: str
) -> bool:
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(browserless_url)
        try:
            context = browser.contexts[0] if browser.contexts else await browser.new_context()
            page = await context.new_page()

            await page.goto(LOGIN_URL, wait_until="networkidle", timeout=30000)
            await page.fill("#accessCode", username)
            await page.fill("#password", password)
            await page.click("#login_btn")

            await page.wait_for_url("**/capricorn*", timeout=30000)

            current_url = page.url
            if "login" in current_url.lower():
                return False

            return True
        finally:
            await browser.close()
