"""WebDriver lifecycle and diagnostic screenshots on assertion failures."""
import os
import re
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


@pytest.fixture
def driver(request):
    options = Options()
    options.add_argument("--window-size=1440,1000")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    if os.environ.get("HEADLESS", "1") == "1":
        options.add_argument("--headless=new")

    # Selenium Manager locates the Chrome/Chromium driver automatically.
    web_driver = webdriver.Chrome(options=options)
    request.node.web_driver = web_driver
    yield web_driver
    web_driver.quit()


@pytest.fixture
def base_url():
    return os.environ.get("BASE_URL", "http://localhost:8080")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return
    driver = getattr(item, "web_driver", None)
    if driver is None:
        return
    folder = Path("artifacts/screenshots")
    folder.mkdir(parents=True, exist_ok=True)
    name = re.sub(r"[^a-zA-Z0-9_-]+", "_", item.nodeid)
    try:
        driver.save_screenshot(str(folder / f"{name}.png"))
    except Exception as exc:
        print(f"Не удалось сохранить скриншот: {exc}")
