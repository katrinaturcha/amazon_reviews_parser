import time
import pandas as pd

from config import AMAZON_EMAIL, AMAZON_PASSWORD, AMAZON_REGIONS, AMAZON_ASINS, OUTPUT_XLSX
from amazon_parser.driver import create_driver
from amazon_parser.auth import accept_cookies, login_to_amazon
from amazon_parser.reviews import (
    wait_if_captcha,
    open_reviews_page,
    translate_reviews_if_possible,
    collect_reviews,
)


def collect_amazon_reviews(asins: list[str], regions: list[str]) -> pd.DataFrame:
    all_reviews = []
    driver = create_driver()

    try:
        driver.get("https://www.amazon.de")
        time.sleep(5)

        accept_cookies(driver)
        login_to_amazon(driver, AMAZON_EMAIL, AMAZON_PASSWORD)

        count = 0
        for region in regions:
            for asin in asins:
                count += 1
                product_url = f"https://www.amazon.{region}/dp/{asin}"

                print("=" * 90)
                print(f"{count}. Открываем товар: {product_url}")

                try:
                    driver.get(product_url)
                    time.sleep(5)
                    wait_if_captcha(driver)

                    if "cart" in driver.current_url:
                        print("Попали в корзину, пропускаю")
                        continue

                    error_images = driver.find_elements(
                        "xpath",
                        "//img[contains(@alt, \"Sorry! We couldn't find that page\")]",
                    )
                    if error_images:
                        print("Страница товара не найдена, пропускаю")
                        continue

                    if not open_reviews_page(driver, asin, region):
                        continue

                    wait_if_captcha(driver)
                    translate_reviews_if_possible(driver)

                    print("Сбор позитивных отзывов")
                    positive_reviews = collect_reviews(driver, "positive", region)
                    print(f"Собрано позитивных отзывов: {len(positive_reviews)}")

                    print("Сбор критичных отзывов")
                    critical_reviews = collect_reviews(driver, "critical", region)
                    print(f"Собрано критичных отзывов: {len(critical_reviews)}")

                    product_reviews = positive_reviews + critical_reviews
                    for review in product_reviews:
                        review["ASIN"] = asin
                        review["URL"] = product_url
                        review["Region"] = region

                    all_reviews.extend(product_reviews)
                    print(f"Всего собрано отзывов: {len(all_reviews)}")

                except Exception as e:
                    print(f"Ошибка при обработке {product_url}: {e}")
                    continue

    finally:
        driver.quit()

    return pd.DataFrame(all_reviews)


if __name__ == "__main__":
    if not AMAZON_ASINS:
        raise ValueError("В .env не указаны AMAZON_ASINS")

    OUTPUT_XLSX.parent.mkdir(parents=True, exist_ok=True)

    df = collect_amazon_reviews(AMAZON_ASINS, AMAZON_REGIONS)
    df.to_excel(OUTPUT_XLSX, index=False)

    print("=" * 90)

    print(f"Готово. Сохранено строк: {len(df)}")
    print(f"Файл: {OUTPUT_XLSX}")
