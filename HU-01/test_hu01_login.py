import time

from selenium.webdriver.common.by import By

from test_helpers import go_to_login, type_text, wait_clickable, wait_visible


def test_hu01_camino_feliz_login_valido_menos_3_5s(driver, base_url):
    go_to_login(driver, base_url)

    user_input = wait_visible(driver, By.ID, "login-user")
    password_input = wait_visible(driver, By.ID, "login-password")

    assert user_input.get_attribute("placeholder") == "admin"
    assert password_input.get_attribute("type") == "password"

    type_text(driver, "login-user", "admin")
    type_text(driver, "login-password", "admin123456")

    start = time.perf_counter()
    wait_clickable(driver, By.ID, "login-submit").click()
    wait_visible(driver, By.ID, "dashboard", timeout=8)
    elapsed = time.perf_counter() - start

    assert elapsed < 3.5, f"El login tardó {elapsed:.2f}s (límite: 3.5s)."


def test_hu01_prueba_negativa_error_en_campos_vacios_y_credenciales_invalidas(
    driver, base_url
):
    go_to_login(driver, base_url)

    wait_clickable(driver, By.ID, "login-submit").click()
    empty_error = wait_visible(driver, By.ID, "login-error", timeout=2)
    assert "incorrectos" in empty_error.text.lower()

    go_to_login(driver, base_url)
    type_text(driver, "login-user", "admin")
    type_text(driver, "login-password", "clave_invalida")

    start = time.perf_counter()
    wait_clickable(driver, By.ID, "login-submit").click()
    invalid_error = wait_visible(driver, By.ID, "login-error", timeout=3)
    elapsed = time.perf_counter() - start

    assert "incorrectos" in invalid_error.text.lower()
    assert elapsed <= 2.0, f"El error tardó {elapsed:.2f}s (límite: 2.0s)."


def test_hu01_prueba_limites_password_maximo_15_caracteres(driver, base_url):
    go_to_login(driver, base_url)

    password_input = wait_visible(driver, By.ID, "login-password")
    long_password = "A" * 25
    password_input.send_keys(long_password)

    current_value = password_input.get_attribute("value")
    maxlength = password_input.get_attribute("maxlength")

    assert maxlength == "15"
    assert len(current_value) == 15
