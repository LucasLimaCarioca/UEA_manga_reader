import os

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service


@pytest.fixture
def browser(tmp_path):
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1100")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument(f"--user-data-dir={tmp_path / 'chrome-profile'}")
    # Chrome headless pode iniciar sem mouse. Habilita o hover de um desktop.
    options.add_argument(
        "--blink-settings=primaryHoverType=2,availableHoverTypes=2,"
        "primaryPointerType=4,availablePointerTypes=4"
    )

    binary_path = os.environ.get("HANABIRA_CHROME_BINARY")
    if binary_path:
        options.binary_location = binary_path

    driver_path = os.environ.get("HANABIRA_CHROMEDRIVER")
    with webdriver.Chrome(service=Service(executable_path=driver_path), options=options) as driver:
        driver.set_page_load_timeout(30)
        driver.set_script_timeout(5)
        yield driver
