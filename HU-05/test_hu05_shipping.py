from selenium.webdriver.common.by import By

from test_helpers import (
    login_as_admin,
    open_tab,
    select_radix_option,
    type_text,
    wait_clickable,
    wait_visible,
)


def _open_shipping(driver):
    open_tab(driver, "envios")
    wait_visible(driver, By.ID, "shipping-view")


def _open_add_shipment_dialog(driver):
    wait_clickable(driver, By.ID, "shipping-add-btn").click()
    wait_visible(driver, By.ID, "shipment-dialog-add")


def test_hu05_camino_feliz_registrar_editar_y_confirmar_eliminacion_envio(
    driver, base_url
):
    login_as_admin(driver, base_url)
    _open_shipping(driver)

    _open_add_shipment_dialog(driver)
    type_text(driver, "shipment-producto", "Guitarra Envio")
    type_text(driver, "shipment-cliente", "Andrea QA")
    type_text(driver, "shipment-direccion", "Av Siempre Viva 742")
    type_text(driver, "shipment-telefono", "3124567890")
    type_text(driver, "shipment-notas", "Entrega en la tarde")
    wait_clickable(driver, By.ID, "shipment-form-submit").click()

    wait_visible(
        driver,
        By.XPATH,
        "//table[@id='shipping-table']//td[contains(normalize-space(), 'Guitarra Envio')]",
    )
    assert "1 envío" in wait_visible(driver, By.ID, "shipping-count").text

    wait_clickable(driver, By.CSS_SELECTOR, "button[id^='shipment-edit-']").click()
    wait_visible(driver, By.ID, "shipment-dialog-edit")
    select_radix_option(driver, "shipment-estado", "shipment-estado-enviado")
    wait_clickable(driver, By.ID, "shipment-form-submit").click()

    wait_visible(
        driver,
        By.XPATH,
        "//table[@id='shipping-table']//td[contains(normalize-space(), 'Enviado')]",
    )

    wait_clickable(driver, By.CSS_SELECTOR, "button[id^='shipment-delete-']").click()
    assert wait_visible(driver, By.ID, "shipment-delete-confirm").is_displayed()
    wait_clickable(driver, By.ID, "shipment-delete-cancel").click()

    wait_visible(
        driver,
        By.XPATH,
        "//table[@id='shipping-table']//td[contains(normalize-space(), 'Guitarra Envio')]",
    )


def test_hu05_prueba_negativa_no_registrar_envio_sin_producto_y_cliente(
    driver, base_url
):
    login_as_admin(driver, base_url)
    _open_shipping(driver)

    _open_add_shipment_dialog(driver)
    type_text(driver, "shipment-direccion", "Calle 100")
    type_text(driver, "shipment-telefono", "3005558888")
    wait_clickable(driver, By.ID, "shipment-form-submit").click()

    assert wait_visible(driver, By.ID, "shipment-dialog-add").is_displayed()
    assert len(driver.find_elements(By.CSS_SELECTOR, "[id^='shipment-row-']")) == 0


def test_hu05_prueba_limites_telefono_envio_no_acepta_letras(driver, base_url):
    login_as_admin(driver, base_url)
    _open_shipping(driver)

    _open_add_shipment_dialog(driver)
    type_text(driver, "shipment-producto", "Pedido Limite")
    type_text(driver, "shipment-cliente", "Cliente Limite")
    type_text(driver, "shipment-direccion", "Direccion Limite")

    phone_input = wait_visible(driver, By.ID, "shipment-telefono")
    phone_input.send_keys("abc123def456")
    assert phone_input.get_attribute("value") == "123456"

    wait_clickable(driver, By.ID, "shipment-form-submit").click()

    row = wait_visible(
        driver,
        By.XPATH,
        "//table[@id='shipping-table']//tr[td[contains(normalize-space(), 'Pedido Limite')]]",
    )
    assert "123456" in row.text
