import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


def accept_cookies(driver, timeout: int = 10) -> None:
    wait = WebDriverWait(driver, timeout)

    try:
        print("Пытаюсь принять cookies...")
        accept_btn = wait.until(
            EC.element_to_be_clickable((By.ID, "sp-cc-accept"))
        )
        driver.execute_script("arguments[0].click();", accept_btn)
        print("Cookies accepted")
        time.sleep(2)
    except Exception as e:
        print("Cookies button not found / уже приняты:", e)


def open_login_page(driver, timeout: int = 30) -> bool:
    wait = WebDriverWait(driver, timeout)

    try:
        print("Ищу ссылку логина...")
        login_link = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "#nav-link-accountList a"))
        )

        login_href = login_link.get_attribute("href")
        print("Login href:", login_href)

        driver.get(login_href)
        time.sleep(3)

        wait.until(EC.presence_of_element_located((By.ID, "ap_email")))
        print("Страница логина открыта")
        return True

    except Exception as e:
        print("Не удалось открыть страницу логина:", e)
        return False


def login_to_amazon(driver, email: str, password: str, timeout: int = 30) -> bool:
    wait = WebDriverWait(driver, timeout)

    if not email or not password:
        print("AMAZON_EMAIL или AMAZON_PASSWORD пустые. Проверь .env")
        return False

    if not open_login_page(driver, timeout=timeout):
        return False

    try:
        print("Ввожу email...")
        email_input = wait.until(EC.presence_of_element_located((By.ID, "ap_email")))
        email_input.clear()
        email_input.send_keys(email)
        print("Email введен")

        time.sleep(1)
        print("Нажимаю Continue...")

        # Важно: на Amazon бывает span#continue и input#continue одновременно.
        # Кликаем именно input.a-button-input.
        continue_btn = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "input#continue.a-button-input"))
        )
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", continue_btn)
        time.sleep(1)
        driver.execute_script("arguments[0].click();", continue_btn)
        print("Continue нажата")
        time.sleep(4)

    except Exception as e:
        print("Ошибка ввода email или нажатия Continue:", e)
        return False

    try:
        print("Ввожу пароль...")
        password_input = wait.until(EC.presence_of_element_located((By.ID, "ap_password")))
        password_input.clear()
        password_input.send_keys(password)
        print("Пароль введен")

        sign_in_btn = wait.until(EC.element_to_be_clickable((By.ID, "signInSubmit")))
        driver.execute_script("arguments[0].click();", sign_in_btn)
        print("Логин отправлен")
        time.sleep(10)

    except Exception as e:
        print("Ошибка ввода пароля:", e)
        return False

    try:
        account_text = wait.until(
            EC.presence_of_element_located((By.ID, "nav-link-accountList-nav-line-1"))
        ).text
        print("Текст аккаунта:", account_text)
    except Exception as e:
        print("Не удалось проверить логин. Возможно, Amazon требует OTP/капчу:", e)

    return True
