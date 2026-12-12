import os
import time
from datetime import datetime
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# ------------------------------------------------------------------
# Paths
# ------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
RESUME_PATH = BASE_DIR / "Daivik_Awasthi_Resume.pdf"
# Dedicated Chrome profile used only by this script. Log in once with
# `python naukri.py --login`; the session then persists in this folder.
# No credentials are stored by the script.
CHROME_USER_DATA = BASE_DIR / "naukri_profile"
NAUKRI_PROFILE_URL = "https://www.naukri.com/mnjuser/profile"


def build_driver():
    options = Options()
    # Naukri's CDN returns "Access Denied" to headless Chrome, so run headed
    # unless HEADLESS=1 is set explicitly.
    if os.getenv("HEADLESS") == "1":
        options.add_argument("--headless=new")
    options.add_argument(f"--user-data-dir={CHROME_USER_DATA}")
    options.add_argument("--window-size=1400,1000")
    options.add_argument("--disable-blink-features=AutomationControlled")
    # Let Chrome use the real macOS Keychain for its own cookie encryption.
    options.add_experimental_option(
        "excludeSwitches", ["use-mock-keychain", "password-store", "enable-automation"]
    )
    return webdriver.Chrome(options=options)


def login():
    """Open the dedicated profile so you can log in to Naukri by hand, once."""
    driver = build_driver()
    try:
        driver.get("https://www.naukri.com/nlogin/login")
        print("Log in to Naukri in the opened window (waiting up to 5 minutes)...")
        WebDriverWait(driver, 300).until(
            lambda d: "naukri.com" in d.current_url
            and "login" not in d.current_url
            and any(c["name"] == "nauk_at" for c in d.get_cookies())
        )
        time.sleep(5)  # let Chrome flush cookies to disk
        print("Logged in. Session saved to", CHROME_USER_DATA)
    finally:
        driver.quit()


def update_naukri():
    if not CHROME_USER_DATA.exists():
        raise RuntimeError("No saved session. Run: ./venv/bin/python naukri.py --login")
    if not RESUME_PATH.exists():
        raise RuntimeError(f"Resume not found: {RESUME_PATH}")

    driver = build_driver()

    try:
        print("Navigating to Naukri Profile...")
        driver.get(NAUKRI_PROFILE_URL)

        wait = WebDriverWait(driver, 25)

        # ---------------- SESSION CHECK ----------------
        if driver.title == "Access Denied":
            raise RuntimeError("Naukri blocked the browser (Access Denied). Run without HEADLESS=1.")
        if "login" in driver.current_url:
            raise RuntimeError(
                "Naukri session expired. Run: ./venv/bin/python naukri.py --login"
            )

        # ---------------- UPLOAD ----------------
        # Naukri Campus profile: a plain file input, and the upload is saved
        # as soon as the file is chosen (no confirm dialogs).
        print("Locating Resume Upload element...")
        upload_input = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input.upload-input"))
        )

        print(f"Uploading resume: {RESUME_PATH}")
        upload_input.send_keys(str(RESUME_PATH))

        # Verify: reload and check the profile shows today's upload date
        today = datetime.now()
        expected = f"Uploaded on {today.strftime('%b')} {today.day}, {today.year}"
        time.sleep(5)
        driver.get(NAUKRI_PROFILE_URL)
        wait.until(EC.presence_of_element_located(
            (By.XPATH, f"//*[contains(text(), '{expected}')]")
        ))

        print("✅ Resume updated successfully")

    except Exception as e:
        print(f"❌ Error: {e}")
        driver.save_screenshot(str(BASE_DIR / "error_screenshot.png"))
        print(f"📸 Screenshot saved to {BASE_DIR / 'error_screenshot.png'}")
        raise
    finally:
        driver.quit()


if __name__ == "__main__":
    import sys

    if "--login" in sys.argv:
        login()
    else:
        update_naukri()
