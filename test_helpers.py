import re
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

ADMIN_USER = "admin"
ADMIN_PASSWORD = "admin123456"


def wait_visible(driver: WebDriver, by: By, locator: str, timeout: float = 8):
    return WebDriverWait(driver, timeout).until(
        EC.visibility_of_element_located((by, locator))
    )


def wait_clickable(driver: WebDriver, by: By, locator: str, timeout: float = 8):
    return WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable((by, locator))
    )


def type_text(driver: WebDriver, element_id: str, value: str):
    element = wait_clickable(driver, By.ID, element_id)
    element.clear()
    element.send_keys(value)
    return element


def go_to_login(driver: WebDriver, base_url: str):
    driver.get(base_url)
    wait_visible(driver, By.ID, "login-page")


def login_as_admin(driver: WebDriver, base_url: str, max_seconds: float | None = None):
    go_to_login(driver, base_url)
    type_text(driver, "login-user", ADMIN_USER)
    type_text(driver, "login-password", ADMIN_PASSWORD)

    start = time.perf_counter()
    wait_clickable(driver, By.ID, "login-submit").click()
    wait_visible(driver, By.ID, "dashboard", timeout=10)
    elapsed = time.perf_counter() - start

    if max_seconds is not None:
        assert (
            elapsed < max_seconds
        ), f"El login tardó {elapsed:.2f}s y excede el límite de {max_seconds:.2f}s"
    return elapsed


def open_tab(driver: WebDriver, tab_key: str):
    wait_clickable(driver, By.ID, f"tab-{tab_key}").click()


def select_radix_option(driver: WebDriver, trigger_id: str, option_id: str):
    wait_clickable(driver, By.ID, trigger_id).click()
    wait_clickable(driver, By.ID, option_id).click()


def currency_to_float(value: str) -> float:
    normalized = re.sub(r"[^0-9.,-]", "", value).replace(",", "")
    return float(normalized)
