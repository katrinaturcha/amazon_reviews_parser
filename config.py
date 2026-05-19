from pathlib import Path
from dotenv import load_dotenv
import os

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

AMAZON_EMAIL = os.getenv("AMAZON_EMAIL", "").strip()
AMAZON_PASSWORD = os.getenv("AMAZON_PASSWORD", "").strip()
AMAZON_REGIONS = [x.strip() for x in os.getenv("AMAZON_REGIONS", "de").split(",") if x.strip()]
AMAZON_ASINS = [x.strip() for x in os.getenv("AMAZON_ASINS", "").split(",") if x.strip()]
OUTPUT_XLSX = BASE_DIR / os.getenv("OUTPUT_XLSX", "output/amazon_reviews.xlsx")
