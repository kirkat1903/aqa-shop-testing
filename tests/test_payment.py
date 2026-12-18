"""UI regression tests linked to the published GitHub bug reports.

Expected course outcome: the positive control passes and the three bug
regressions fail against the intentionally defective training application.
"""
from pages.shop_page import ShopPage


APPROVED = "4444 4444 4444 4441"
DECLINED = "4444 4444 4444 4442"


def test_approved_card_payment_smoke(driver, base_url):
    """Positive control: approved test card returns a success notification."""
    page = ShopPage(driver, base_url).open().select_payment()
    result = page.fill_card(number=APPROVED).submit().result_text()
    assert "Операция одобрена Банком." in result


def test_declined_card_must_show_bank_refusal(driver, base_url):
    """Issue #1: DECLINED bank status must not be reported as success."""
    page = ShopPage(driver, base_url).open().select_payment()
    result = page.fill_card(number=DECLINED).submit().result_text()
    assert "Банк отказал" in result and "Операция одобрена Банком." not in result, (
        "Issue #1: карта DECLINED отображается как успешная оплата. "
        f"Фактический текст страницы: {result!r}"
    )


def test_numeric_cardholder_name_is_rejected(driver, base_url):
    """Issue #2: name consisting entirely of digits is invalid."""
    page = ShopPage(driver, base_url).open().select_payment()
    result = page.fill_card(number=APPROVED, holder="123456").submit().result_text()
    assert "Неверный формат" in result and "Операция одобрена Банком." not in result, (
        "Issue #2: форма принимает числовое имя владельца и одобряет оплату. "
        f"Фактический текст страницы: {result!r}"
    )


def test_zero_expiration_month_is_rejected(driver, base_url):
    """Issue #3: expiration month 00 is outside the valid range 01..12."""
    page = ShopPage(driver, base_url).open().select_payment()
    result = page.fill_card(number=APPROVED, month="00").submit().result_text()
    assert "Неверно указан срок действия карты" in result and "Операция одобрена Банком." not in result, (
        "Issue #3: форма принимает месяц окончания действия карты 00. "
        f"Фактический текст страницы: {result!r}"
    )
