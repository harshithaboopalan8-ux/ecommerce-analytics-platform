"""
Small supporting script — scrapes publicly listed prices for a given
product search term from a books e-commerce demo site
(books.toscrape.com, built for scraping practice) as a stand-in for
"market context" data. Swap the target site/selectors for a real
competitor page if needed.

Usage:
    python scrape_prices.py --query "travel"
"""

import argparse
import requests
from bs4 import BeautifulSoup
import pandas as pd


def scrape_category_prices(category_url):
    resp = requests.get(category_url, timeout=10)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    rows = []
    for product in soup.select("article.product_pod"):
        title = product.h3.a["title"]
        price_text = product.select_one(".price_color").text.strip()
        price = float(price_text.replace("£", ""))
        availability = product.select_one(".availability").text.strip()
        rows.append({"title": title, "price_gbp": price, "availability": availability})

    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="https://books.toscrape.com/catalogue/category/books/travel_2/index.html",
                         help="Category page to scrape")
    parser.add_argument("--out", default="../data/raw/market_prices.csv")
    args = parser.parse_args()

    df = scrape_category_prices(args.url)
    df.to_csv(args.out, index=False)
    print(df.head())
    print(f"Saved {len(df)} rows to {args.out}")


if __name__ == "__main__":
    main()
