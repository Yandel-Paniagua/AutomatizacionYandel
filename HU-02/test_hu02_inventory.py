import pytest
from selenium.webdriver.common.by import By

from test_helpers import (
    currency_to_float,
    login_as_admin,
    select_radix_option,
    type_text,
    wait_clickable,
    wait_visible,
)


def _open_add_product_dialog(driver):
    wait_clickable(driver, By.ID, "toolbar-add").click()
    wait_visible(driver, By.ID, "dialog-add")


def test_hu02_camino_feliz_agregar_producto_y_ver_metricas(driver, base_url):
    login_as_admin(driver, base_url)

    _open_add_product_dialog(driver)
    type_text(driver, "form-nombre", "Guitarra QA")
    type_text(driver, "form-artista", "Fender")
    select_radix_option(driver, "form-categoria", "form-cat-instrumento")
    type_text(driver, "form-precio", "50000")
    type_text(driver, "form-stock", "3")
    type_text(driver, "form-descripcion", "Edicion para pruebas")

    wait_clickable(driver, By.ID, "form-submit").click()

    wait_visible(
        driver,
        By.XPATH,
        "//table[@id='inventory-table']//td[contains(normalize-space(), 'Guitarra QA')]",
    )

    assert wait_visible(driver, By.ID, "stat-products-value").text.strip() == "1"
    assert wait_visible(driver, By.ID, "stat-units-value").text.strip() == "3"

    value_text = wait_visible(driver, By.ID, "stat-value-amount").text
    assert currency_to_float(value_text) == pytest.approx(150000.0)


def test_hu02_prueba_negativa_no_permitir_producto_sin_precio(driver, base_url):
    login_as_admin(driver, base_url)

    _open_add_product_dialog(driver)
    type_text(driver, "form-nombre", "Producto sin precio")
    type_text(driver, "form-artista", "Marca QA")
    type_text(driver, "form-stock", "2")

    wait_clickable(driver, By.ID, "form-submit").click()

    assert wait_visible(driver, By.ID, "dialog-add").is_displayed()
    assert len(driver.find_elements(By.CSS_SELECTOR, "[id^='row-']")) == 0


def test_hu02_prueba_limites_precio_minimo_20000_aceptado(driver, base_url):
    login_as_admin(driver, base_url)

    _open_add_product_dialog(driver)
    type_text(driver, "form-nombre", "Producto limite")
    type_text(driver, "form-artista", "Marca Limite")
    type_text(driver, "form-precio", "20000")
    type_text(driver, "form-stock", "2")

    wait_clickable(driver, By.ID, "form-submit").click()

    row = wait_visible(
        driver,
        By.XPATH,
        "//table[@id='inventory-table']//tr[td[contains(normalize-space(), 'Producto limite')]]",
    )
    assert "$20000.00" in row.text.replace(" ", "")

    value_text = wait_visible(driver, By.ID, "stat-value-amount").text
    assert currency_to_float(value_text) == pytest.approx(40000.0)
