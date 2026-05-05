import requests
import pandas as pd
from datetime import datetime


def get_bitcoin_price():
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {
        "ids": "bitcoin",
        "vs_currencies": "usd"
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()
    return data["bitcoin"]["usd"]


def save_price_to_csv(price, filename="bitcoin_prices.csv"):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    new_data = pd.DataFrame([
        {
            "datetime": now,
            "symbol": "BTC",
            "price_usd": price
        }
    ])

    try:
        old_data = pd.read_csv(filename)
        all_data = pd.concat([old_data, new_data], ignore_index=True)
    except FileNotFoundError:
        all_data = new_data

    all_data.to_csv(filename, index=False, encoding="utf-8-sig")
    return all_data


def generate_report(data, filename="bitcoin_report.xlsx"):
    summary = {
        "total_records": len(data),
        "average_price": data["price_usd"].mean(),
        "highest_price": data["price_usd"].max(),
        "lowest_price": data["price_usd"].min(),
        "latest_price": data["price_usd"].iloc[-1],
    }

    summary_df = pd.DataFrame([summary])

    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        data.to_excel(writer, sheet_name="Raw Data", index=False)
        summary_df.to_excel(writer, sheet_name="Summary", index=False)

    print(f"Report generated: {filename}")


def main():
    price = get_bitcoin_price()
    print(f"Current BTC price: ${price}")

    data = save_price_to_csv(price)
    generate_report(data)


if __name__ == "__main__":
    main()