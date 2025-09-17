import os
import pyotp
import time
import logging
from dotenv import load_dotenv

# Load env variables
load_dotenv()

try:
    from SmartApi.smartConnect import SmartConnect
except ImportError:
    raise ImportError("Could not import SmartApi. Make sure smartapi-python is installed.")

logging.basicConfig(level=logging.DEBUG, format="%(levelname)s: %(message)s")

SMARTAPI_CLIENT_CODE = os.getenv("SMARTAPI_CLIENT_CODE")
SMARTAPI_MPIN = os.getenv("SMARTAPI_MPIN")
SMARTAPI_PASSWORD = os.getenv("SMARTAPI_PASSWORD")
SMARTAPI_TOTP_SECRET = os.getenv("SMARTAPI_TOTP_SECRET")
SMARTAPI_API_KEY = os.getenv("SMARTAPI_API_KEY")

if not all([SMARTAPI_CLIENT_CODE, SMARTAPI_MPIN, SMARTAPI_PASSWORD, SMARTAPI_TOTP_SECRET, SMARTAPI_API_KEY]):
    logging.error("❌ Missing one or more SmartAPI credentials. Check your .env file.")
    exit(1)

smartApi = SmartConnect(api_key=SMARTAPI_API_KEY)
totp = pyotp.TOTP(SMARTAPI_TOTP_SECRET)

def try_login():
    for attempt in range(3):
        code = totp.now()
        logging.debug(f"Trying login with TOTP={code} (attempt {attempt+1})")
        try:
            # Login using MPIN (preferred by AngelOne)
            data = smartApi.generateSession(SMARTAPI_CLIENT_CODE, SMARTAPI_MPIN, code)
            if data and data.get("status") is True:
                logging.info("✅ Login successful!")
                return data
            else:
                logging.warning(f"⚠️ Login failed: {data}")
        except Exception as e:
            logging.error(f"Login attempt {attempt+1} failed: {e}")
        time.sleep(2)
    return None

if __name__ == "__main__":
    session = try_login()
    if session:
        logging.info("Session established. Ready for further API calls.")
    else:
        logging.error("❌ Could not establish session after retries.")
