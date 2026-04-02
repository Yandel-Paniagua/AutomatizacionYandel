from selenium.webdriver.common.by import By

from test_helpers import (
    login_as_admin,
    open_tab,
    type_text,
    wait_clickable,
    wait_visible,
)


def _open_reviews(driver):
    open_tab(driver, "resenas")
    wait_visible(driver, By.ID, "reviews-view")


def _open_add_review_dialog(driver):
    wait_clickable(driver, By.ID, "reviews-add-btn").click()
    wait_visible(driver, By.ID, "review-dialog-add")


def _add_review(driver, nombre, comentario, estrellas):
    _open_add_review_dialog(driver)
    type_text(driver, "review-nombre", nombre)
    type_text(driver, "review-comentario", comentario)
    wait_clickable(driver, By.ID, f"review-star-{estrellas}").click()
    wait_clickable(driver, By.ID, "review-form-submit").click()


def test_hu04_camino_feliz_publicar_resena_y_ver_promedio(driver, base_url):
    login_as_admin(driver, base_url)
    _open_reviews(driver)

    _add_review(driver, "Lucia QA", "Excelente atencion y producto", 4)

    wait_visible(
        driver,
        By.XPATH,
        "//p[starts-with(@id,'review-name-') and contains(normalize-space(), 'Lucia QA')]",
    )

    avg_text = wait_visible(driver, By.ID, "reviews-avg").text
    assert "4.0" in avg_text
    assert "1 reseña" in avg_text


def test_hu04_prueba_negativa_no_guardar_resena_sin_nombre_y_comentario(
    driver, base_url
):
    login_as_admin(driver, base_url)
    _open_reviews(driver)

    _open_add_review_dialog(driver)
    wait_clickable(driver, By.ID, "review-form-submit").click()

    assert wait_visible(driver, By.ID, "review-dialog-add").is_displayed()
    assert len(driver.find_elements(By.CSS_SELECTOR, "[id^='review-card-']")) == 0


def test_hu04_prueba_limites_estrellas_1_y_5_calculo_promedio(driver, base_url):
    login_as_admin(driver, base_url)
    _open_reviews(driver)

    _add_review(driver, "Cliente Cinco", "Muy bien", 5)
    _add_review(driver, "Cliente Uno", "No me gusto", 1)

    avg_text = wait_visible(driver, By.ID, "reviews-avg").text
    assert "3.0" in avg_text
    assert "2 reseñas" in avg_text
