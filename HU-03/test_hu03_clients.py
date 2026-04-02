import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from test_helpers import (
    login_as_admin,
    open_tab,
    type_text,
    wait_clickable,
    wait_visible,
)


def _open_clients(driver):
    open_tab(driver, "clientes")
    wait_visible(driver, By.ID, "clients-view")


def _open_add_client_dialog(driver):
    wait_clickable(driver, By.ID, "clients-add-btn").click()
    wait_visible(driver, By.ID, "client-dialog-add")


def test_hu03_camino_feliz_agregar_buscar_editar_cliente(driver, base_url):
    login_as_admin(driver, base_url)
    _open_clients(driver)

    _open_add_client_dialog(driver)
    type_text(driver, "client-nombre", "Carlos QA")
    type_text(driver, "client-email", "carlos.qa@example.com")
    type_text(driver, "client-telefono", "3001234567")
    type_text(driver, "client-direccion", "Calle 10 #22-10")
    type_text(driver, "client-notas", "Cliente frecuente")

    start = time.perf_counter()
    wait_clickable(driver, By.ID, "client-form-submit").click()
    wait_visible(
        driver,
        By.XPATH,
        "//table[@id='clients-table']//td[contains(normalize-space(), 'Carlos QA')]",
        timeout=5,
    )
    WebDriverWait(driver, 5).until(
        EC.invisibility_of_element_located((By.ID, "client-dialog-add"))
    )
    elapsed = time.perf_counter() - start
    assert elapsed < 3.0, f"El cliente se reflejó en {elapsed:.2f}s (límite 3.0s)."

    search_input = wait_visible(driver, By.ID, "clients-search")
    driver.execute_script(
        "arguments[0].value = arguments[1];"
        "arguments[0].dispatchEvent(new Event('input', { bubbles: true }));",
        search_input,
        "carlos.qa@example.com",
    )
    wait_visible(
        driver,
        By.XPATH,
        "//table[@id='clients-table']//td[contains(normalize-space(), 'Carlos QA')]",
    )

    wait_clickable(driver, By.CSS_SELECTOR, "button[id^='client-edit-']").click()
    wait_visible(driver, By.ID, "client-dialog-edit")
    type_text(driver, "client-telefono", "3009990001")
    wait_clickable(driver, By.ID, "client-form-submit").click()

    wait_visible(
        driver,
        By.XPATH,
        "//table[@id='clients-table']//td[contains(normalize-space(), '3009990001')]",
    )


def test_hu03_prueba_negativa_no_permitir_cliente_sin_campos_obligatorios(
    driver, base_url
):
    login_as_admin(driver, base_url)
    _open_clients(driver)

    _open_add_client_dialog(driver)
    type_text(driver, "client-email", "sin.campos@example.com")
    wait_clickable(driver, By.ID, "client-form-submit").click()

    assert wait_visible(driver, By.ID, "client-dialog-add").is_displayed()
    assert len(driver.find_elements(By.CSS_SELECTOR, "[id^='client-row-']")) == 0


def test_hu03_prueba_limites_telefono_no_acepta_letras(driver, base_url):
    """HU-03 límites: teléfono solo debe conservar números cuando se ingresan letras."""
    login_as_admin(driver, base_url)
    _open_clients(driver)

    _open_add_client_dialog(driver)
    type_text(driver, "client-nombre", "Cliente Limite")
    type_text(driver, "client-email", "limite@example.com")
    type_text(driver, "client-direccion", "Zona Limite 123")

    phone_input = wait_visible(driver, By.ID, "client-telefono")
    phone_input.send_keys("abc123xyz")
    assert phone_input.get_attribute("value") == "123"

    wait_clickable(driver, By.ID, "client-form-submit").click()
    wait_visible(
        driver,
        By.XPATH,
        "//table[@id='clients-table']//td[contains(normalize-space(), '123')]",
    )
