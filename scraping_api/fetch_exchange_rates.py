"""
Small supporting script — pulls daily USD exchange rates via a free REST
API and writes them to a CSV that can be joined against order data to
express revenue in a consistent reporting currency.

Usage:
    python fetch_exchange_rates.py --base USD --symbols BRL,EUR,GBP
"""

import argparse
import requests
import pandas as pd
from datetime import date


def fetch_rates(base, symbols):
    url = f"https://api.exchangerate.host/latest"
    resp = requests.get(url, params={"base": base, "symbols": symbols}, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    rows = [{"date": date.today().isoformat(), "base": base, "currency": k, "rate": v}
            for k, v in data["rates"].items()]
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="USD")
    parser.add_argument("--symbols", default="BRL,EUR,GBP")
    parser.add_argument("--out", default="../data/raw/exchange_rates.csv")
    args = parser.parse_args()

    df = fetch_rates(args.base, args.symbols)
    df.to_csv(args.out, index=False)
    print(df)
    print(f"Saved to {args.out}")


if __name__ == "__main__":
    main()
