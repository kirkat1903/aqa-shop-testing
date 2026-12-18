"""Selenium Page Object for the tour payment form.

The bundled frontend does not expose data-test-id attributes.
The current form has exactly five inputs in a documented order; if the
frontend changes, adjust the selectors here rather than in test cases.
"""
from datetime import date

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class ShopPage:
    BUY_BUTTON = (By.XPATH, "//button[normalize-space(.)='Купить']")
    CREDIT_BUTTON = (By.XPATH, "//button[contains(normalize-space(.), 'Купить в кредит')]")
    FORM = (By.CSS_SELECTOR, "form")
    INPUTS = (By.CSS_SELECTOR, "input")

    def __init__(self, driver, base_url: str):
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.wait = WebDriverWait(driver, 20)

    def open(self):
        self.driver.get(self.base_url)
        self.wait.until(EC.element_to_be_clickable(self.BUY_BUTTON))
        return self

    def select_payment(self):
        self.wait.until(EC.element_to_be_clickable(self.BUY_BUTTON)).click()
        self.wait.until(EC.visibility_of_element_located(self.FORM))
        return self

    def select_credit(self):
        self.wait.until(EC.element_to_be_clickable(self.CREDIT_BUTTON)).click()
        self.wait.until(EC.visibility_of_element_located(self.FORM))
        return self

    def fill_card(self, *, number: str, month: str = "12", year: str | None = None,
                  holder: str = "IVAN IVANOV", cvc: str = "123"):
        form = self.driver.find_element(*self.FORM)
        inputs = form.find_elements(*self.INPUTS)
        assert len(inputs) == 5, (
            f"Ожидалось 5 полей формы, найдено {len(inputs)}. "
            "Проверьте селекторы в pages/shop_page.py"
        )
        # For a masked card-number input, enter digits without separators.
        year = year if year is not None else f"{(date.today().year + 1) % 100:02d}"
        values = (number.replace(" ", ""), month, year, holder, cvc)
        for field, value in zip(inputs, values):
            field.clear()
            field.send_keys(value)
        return self

    def submit(self):
        self.wait.until(EC.element_to_be_clickable(
            (By.XPATH, "//button[contains(normalize-space(.), 'Продолжить')]")
        )).click()
        return self

    def result_text(self):
        """Wait for a bank result or client-side validation feedback."""
        signals = (
            "Операция одобрена Банком.",
            "Банк отказал",
            "Неверный формат",
            "Неверно указан срок действия карты",
            "Истёк срок действия карты",
        )

        def find_result(driver):
            body_text = driver.find_element(By.TAG_NAME, "body").text
            return body_text if any(item in body_text for item in signals) else False

        return self.wait.until(find_result)
