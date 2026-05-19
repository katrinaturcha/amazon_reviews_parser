import time
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException


def captcha_check(driver) -> bool:
    captcha_elements = driver.find_elements(By.ID, "captchacharacters")
    if captcha_elements:
        print("Капча обнаружена. Реши ее вручную в браузере и нажми Enter в консоли.")
        return True
    return False


def wait_if_captcha(driver) -> None:
    if captcha_check(driver):
        input("После решения капчи нажми Enter...")
        time.sleep(3)


def open_reviews_page(driver, asin: str, region: str, timeout: int = 20) -> bool:
    wait = WebDriverWait(driver, timeout)
    base = f"https://www.amazon.{region}"

    selectors = [
        "#cm_cr_top_reviews_to_arp_button",
        'a[data-hook="see-all-reviews-link-foot"]',
        'a[href*="/product-reviews/"]',
    ]

    for selector in selectors:
        try:
            print(f"Пробую найти кнопку отзывов по селектору: {selector}")
            button = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
            href = button.get_attribute("href")

            if href:
                reviews_url = urljoin(base, href)
                print("Открываю страницу отзывов по href:", reviews_url)
                driver.get(reviews_url)
            else:
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", button)
                time.sleep(1)
                driver.execute_script("arguments[0].click();", button)

            wait.until(EC.presence_of_element_located((By.ID, "cm_cr-review_list")))
            print("Страница отзывов открыта")
            return True

        except TimeoutException:
            continue
        except Exception as e:
            print(f"Не удалось перейти через селектор {selector}: {e}")
            continue

    direct_url = (
        f"{base}/-/en/product-reviews/{asin}"
        f"/ref=cm_cr_dp_d_show_all_top"
        f"?ie=UTF8&reviewerType=all_reviews"
    )

    print("Кнопка не найдена. Открываю страницу отзывов напрямую:")
    print(direct_url)
    driver.get(direct_url)

    try:
        wait.until(EC.presence_of_element_located((By.ID, "cm_cr-review_list")))
        print("Страница отзывов открыта напрямую")
        return True
    except TimeoutException:
        print("Страница отзывов не загрузилась")
        return False


def translate_reviews_if_possible(driver, timeout: int = 5) -> None:
    try:
        translate_button = WebDriverWait(driver, timeout).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, 'a[data-hook="cr-translate-these-reviews-link"]'))
        )
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", translate_button)
        time.sleep(1)
        driver.execute_script("arguments[0].click();", translate_button)
        time.sleep(3)
        print("Отзывы переведены на английский")
    except TimeoutException:
        print("Кнопка перевода отзывов не найдена")
    except Exception as e:
        print("Ошибка при переводе отзывов:", e)


def select_dropdown_option(driver, dropdown_id: str, value: str, timeout: int = 10) -> bool:
    try:
        select_el = WebDriverWait(driver, timeout).until(
            EC.presence_of_element_located((By.ID, dropdown_id))
        )
        Select(select_el).select_by_value(value)
        print(f"Выбрана опция {dropdown_id}: {value}")
        time.sleep(3)
        return True
    except Exception as e:
        print(f"Не удалось выбрать {value} в {dropdown_id}: {e}")
        return False


def click_next_page(driver, timeout: int = 10) -> bool:
    try:
        old_url = driver.current_url

        for _ in range(3):
            try:
                next_li = WebDriverWait(driver, timeout).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "li.a-last"))
                )

                if "a-disabled" in next_li.get_attribute("class"):
                    print("Последняя страница отзывов")
                    return False

                next_button = next_li.find_element(By.TAG_NAME, "a")
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", next_button)
                time.sleep(1)
                driver.execute_script("arguments[0].click();", next_button)

                WebDriverWait(driver, timeout).until(lambda d: d.current_url != old_url)
                time.sleep(3)
                print("Перешли на следующую страницу")
                return True

            except StaleElementReferenceException:
                print("Элемент Next устарел, повторяю поиск")
                time.sleep(2)

        return False

    except TimeoutException:
        print("Кнопка Next не найдена")
        return False
    except Exception as e:
        print("Ошибка при переходе на следующую страницу:", e)
        return False


def parse_review_data(review_html: str, review_type: str, region: str) -> dict:
    soup = BeautifulSoup(review_html, "html.parser")

    def safe_text(tag, attrs):
        el = soup.find(tag, attrs)
        return el.get_text(" ", strip=True) if el else None

    user_name = safe_text("span", {"class": "a-profile-name"})
    rating = (
        safe_text("i", {"data-hook": "review-star-rating"})
        or safe_text("i", {"data-hook": "cmps-review-star-rating"})
    )
    date = safe_text("span", {"data-hook": "review-date"})

    title = None
    title_tag = soup.find("a", {"data-hook": "review-title"})
    if title_tag:
        parts = []
        for span in title_tag.find_all("span"):
            text = span.get_text(" ", strip=True)
            if text and "out of 5 stars" not in text:
                parts.append(text)
        title = " ".join(parts).strip() if parts else None

    if not title:
        title = safe_text("span", {"class": "cr-original-review-content"})

    body_tag = soup.find("span", {"data-hook": "review-body"}) or soup.find(
        "span", {"class": "cr-original-review-content"}
    )
    review_body = body_tag.get_text(" ", strip=True) if body_tag else None

    if soup.find("span", {"data-hook": "avp-badge"}):
        purchase_status = "Verified Purchase"
    elif soup.find("span", string=lambda x: x and "Vine" in x):
        purchase_status = "Vine"
    else:
        purchase_status = "No"

    review_link = None
    if title_tag and title_tag.has_attr("href"):
        review_link = f"https://www.amazon.{region}" + title_tag["href"]

    style = safe_text("a", {"data-hook": "format-strip"})

    image_tags = soup.find_all("img", {"data-hook": "review-image-tile"})
    images = [img.get("src") for img in image_tags if img.get("src")]

    has_video = "Yes" if (
        soup.find("video")
        or soup.find("div", {"class": "vjs-poster"})
        or soup.find("button", {"class": "vjs-big-play-button"})
    ) else "No"

    helpful = safe_text("span", {"data-hook": "helpful-vote-statement"})

    return {
        "User": user_name,
        "Rating": rating,
        "Title": title,
        "Date": date,
        "Review Body": review_body,
        "Review Type": review_type,
        "Purchase Status": purchase_status,
        "Review Link": review_link,
        "Style": style,
        "Images": "; ".join(images) if images else None,
        "Video": has_video,
        "Helpful": helpful,
    }


def parse_reviews(driver, review_type: str, region: str, timeout: int = 12) -> list[dict]:
    reviews_data = []

    try:
        WebDriverWait(driver, timeout).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, '#cm_cr-review_list li[data-hook="review"]'))
        )
        reviews = driver.find_elements(By.CSS_SELECTOR, '#cm_cr-review_list li[data-hook="review"]')
        print(f"Найдено отзывов на странице: {len(reviews)}")

        for review in reviews:
            html = review.get_attribute("outerHTML")
            reviews_data.append(parse_review_data(html, review_type, region))

    except TimeoutException:
        print(f"Отзывы не найдены для типа: {review_type}")

    return reviews_data


def collect_reviews(driver, review_type: str, region: str) -> list[dict]:
    all_reviews = []

    select_dropdown_option(driver, "star-count-dropdown", review_type)
    select_dropdown_option(driver, "sort-order-dropdown", "recent")

    page = 1
    while True:
        print(f"Парсим страницу {page}, тип отзывов: {review_type}")
        reviews = parse_reviews(driver, review_type, region)

        if reviews:
            all_reviews.extend(reviews)
        else:
            print("На странице нет отзывов, останавливаю сбор")
            break

        if not click_next_page(driver):
            break

        page += 1

    return all_reviews
