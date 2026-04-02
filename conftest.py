import re
import base64
from datetime import datetime
from pathlib import Path

import pytest
from selenium import webdriver

DEFAULT_BASE_URL = "http://localhost:8080"


def pytest_addoption(parser):
    parser.addoption("--base-url", action="store", default=DEFAULT_BASE_URL)
    parser.addoption(
        "--browser", action="store", default="chrome", choices=["chrome", "edge"]
    )
    parser.addoption("--no-headless", action="store_true", default=False)
    parser.addoption(
        "--screenshots-dir",
        action="store",
        default=str(Path("reports") / "screenshots"),
    )


def pytest_configure(config):
    screenshots_dir = Path(config.getoption("--screenshots-dir"))
    screenshots_dir.mkdir(parents=True, exist_ok=True)


@pytest.fixture(scope="session")
def base_url(pytestconfig):
    return pytestconfig.getoption("--base-url")


@pytest.fixture
def driver(pytestconfig):
    browser = pytestconfig.getoption("--browser")
    headless = not pytestconfig.getoption("--no-headless")

    if browser == "chrome":
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        driver_instance = webdriver.Chrome(options=options)
    else:
        options = webdriver.EdgeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
        driver_instance = webdriver.Edge(options=options)

    yield driver_instance
    driver_instance.quit()


@pytest.fixture(autouse=True)
def clean_local_storage(driver, base_url):
    driver.get(base_url)
    driver.delete_all_cookies()
    driver.execute_script("window.localStorage.clear();")
    driver.get(base_url)
    yield


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when != "call":
        return

    driver = item.funcargs.get("driver")
    if not driver:
        return

    screenshots_root = Path(item.config.getoption("--screenshots-dir"))
    screenshots_root.mkdir(parents=True, exist_ok=True)

    normalized_nodeid = item.nodeid.replace("\\", "/")
    first_segment = normalized_nodeid.split("/")[0] if "/" in normalized_nodeid else ""
    hu_folder = first_segment if re.match(r"^HU-\d+$", first_segment) else "otros"

    screenshots_dir = screenshots_root / hu_folder
    screenshots_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    safe_name = re.sub(r"[^A-Za-z0-9_.-]", "_", item.nodeid)
    screenshot_file = screenshots_dir / f"{safe_name}_{report.outcome}_{timestamp}.png"
    driver.save_screenshot(str(screenshot_file))

    html_plugin = item.config.pluginmanager.getplugin("html")
    if html_plugin:
        extras = getattr(report, "extras", [])
        png_bytes = screenshot_file.read_bytes()
        png_base64 = base64.b64encode(png_bytes).decode("utf-8")
        extras.append(html_plugin.extras.png(png_base64))
        report.extras = extras
