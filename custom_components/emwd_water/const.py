DOMAIN = "emwd_water"

CONF_BROWSERLESS_URL = "browserless_url"
CONF_USERNAME = "username"
CONF_PASSWORD = "password"
CONF_METER_ID = "meter_id"

DEFAULT_SCAN_INTERVAL_HOURS = 1

LOGIN_URL = "https://myaccount.emwd.org/app/login.jsp"
DATA_URL_TEMPLATE = (
    "https://myaccount.emwd.org/app/capricorn"
    "?para=smartMeterConsum"
    "&type=hourly"
    "&inquiryType=water"
    "&day={day}"
    "&fromDate={from_date}"
    "&toDate={to_date}"
    "&tab=WATSMCON"
    "&selectedMeterId={meter_id}"
    "&selectedRegisterNumber="
)

CF_TO_GALLONS = 7.48
