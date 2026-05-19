# Amazon Reviews Parser

Проект для запуска в PyCharm. Парсер логинится в Amazon, принимает cookies, открывает товары по ASIN, переходит на страницу отзывов и собирает positive/critical reviews в Excel.

## Структура

```text
amazon_reviews_parser/
├── amazon_parser/
│   ├── __init__.py
│   ├── auth.py
│   ├── driver.py
│   └── reviews.py
├── output/
├── .env
├── .gitignore
├── config.py
├── main.py
├── requirements.txt
└── README.md
```

## Как запустить в PyCharm

1. Открой папку `amazon_reviews_parser` как проект.
2. Создай виртуальное окружение Python.
3. Установи зависимости:

```bash
pip install -r requirements.txt
```

4. Проверь файл `.env`:

```env
AMAZON_EMAIL=...
AMAZON_PASSWORD=...
AMAZON_REGIONS=de
AMAZON_ASINS=B07VK9HGV9
OUTPUT_XLSX=output/amazon_reviews.xlsx
```

Если нужно несколько ASIN, укажи через запятую:

```env
AMAZON_ASINS=B07VK9HGV9,B0797W3LKP
```

Если нужно несколько регионов:

```env
AMAZON_REGIONS=de,com,co.uk
```

5. Запусти `main.py`.

## Важные замечания

- Если Amazon покажет капчу или OTP, код остановится и попросит решить это вручную в открытом браузере.
- Для кнопки Continue используется селектор `input#continue.a-button-input`, потому что на странице Amazon встречаются два элемента с одинаковым `id="continue"`.
- Для перехода к отзывам код сначала ищет кнопку `#cm_cr_top_reviews_to_arp_button`, затем старый селектор, а если кнопка не найдена — строит URL отзывов напрямую по ASIN.
