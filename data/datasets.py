"""Offline CSV dataset loaders for ISOM 3400 Practical Exam Studio."""
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent


def load_penguins() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "penguins.csv")


def load_stocks() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "stocks.csv", parse_dates=["date"], date_format="%b %d %Y")


def load_medals() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "medals.csv", parse_dates=["year"])


def load_ticker_info() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "ticker_info.csv")


def load_pricevolume_sub() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "pricevolume_sub.csv")


def load_taiko() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "taiko_song_data.csv")


def load_retail_orders() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "retail_orders.csv", parse_dates=["order_date"])


def load_university_students() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "university_students.csv")


DATASET_CATALOG = {
    "penguins": ("penguins.csv", "Palmer Penguins (Topic 7 & 8 Exam Sample)", load_penguins),
    "stocks": ("stocks.csv", "Tech Stock Prices 2000-2010 (Topic 8)", load_stocks),
    "medals": ("medals.csv", "Olympic Medals 1992-2024 (Topic 7 Revision)", load_medals),
    "ticker_info": ("ticker_info.csv", "S&P 100 Companies & Market Cap (Assignment 5)", load_ticker_info),
    "pricevolume_sub": ("pricevolume_sub.csv", "Stock Price & Volume GroupBy Sample (Topic 7)", load_pricevolume_sub),
    "taiko": ("taiko_song_data.csv", "Taiko no Tatsujin Song Ratings (Lab 12)", load_taiko),
    "retail_orders": ("retail_orders.csv", "HK Retail E-Commerce Orders (Original Business Scenario)", load_retail_orders),
    "university_students": ("university_students.csv", "University Student GPAs & Majors (Topic 7 Query)", load_university_students),
}
