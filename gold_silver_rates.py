"""
Gold & Silver Rate Crawler for Chennai
======================================
Crawls https://allindiabullion.com/ref/tamil-nadu/chennai
and extracts today's gold and silver rates.

Output: /output/rates.csv (accumulates historical data)

Usage: python src/gold_silver_rates.py
"""

import csv
import os
import re
import time
import requests
from bs4 import BeautifulSoup
from datetime import datetime

# Configuration
URL = "https://allindiabullion.com/ref/tamil-nadu/chennai"
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "rates.csv")

# Headers to mimic browser request
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}


def fetch_prices():
    """Fetch and parse gold/silver rates from the website."""
    print(f"Fetching data from: {URL}")

    response = requests.get(URL, headers=HEADERS, timeout=30)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    rates_data = []

    # Get today's date
    today_date = datetime.now().strftime("%Y-%m-%d")

    # Method 1: Try to extract from Schema.org JSON-LD data
    script_tags = soup.find_all("script", {"type": "application/ld+json"})
    for script in script_tags:
        try:
            import json
            data = json.loads(script.string)
            if "offers" in data:
                print("Found Schema.org data")
                for offer in data["offers"]:
                    name = offer.get("name", "")
                    price = offer.get("price", "")

                    # Parse gold rates
                    if "24K" in name and "per gram" in name:
                        rates_data.append({
                            "date": today_date,
                            "metal": "gold",
                            "category": "24K_pure",
                            "rate_per_unit": price,
                            "unit": "1_gram"
                        })
                    elif "24K" in name and "per 10g" in name:
                        rates_data.append({
                            "date": today_date,
                            "metal": "gold",
                            "category": "24K_pure",
                            "rate_per_unit": price,
                            "unit": "10_grams"
                        })
                    elif "22K" in name and "per gram" in name:
                        rates_data.append({
                            "date": today_date,
                            "metal": "gold",
                            "category": "22K_standard",
                            "rate_per_unit": price,
                            "unit": "1_gram"
                        })
                    elif "22K" in name and "per 10g" in name:
                        rates_data.append({
                            "date": today_date,
                            "metal": "gold",
                            "category": "22K_standard",
                            "rate_per_unit": price,
                            "unit": "10_grams"
                        })
                break
        except (json.JSONDecodeError, AttributeError):
            continue

    # Method 2: Extract silver rate from page heading
    heading = soup.find(string=re.compile(r"Silver.*per kg", re.IGNORECASE))
    if heading:
        # Extract silver price from heading like "Silver: ₹2,67,650 per kg"
        match = re.search(r"Silver[:\s]*₹?([\d,]+)", heading, re.IGNORECASE)
        if match:
            silver_price = match.group(1).replace(",", "")
            rates_data.append({
                "date": today_date,
                "metal": "silver",
                "category": "silver_1kg",
                "rate_per_unit": silver_price,
                "unit": "1_kg"
            })
            print("Found Silver rate from heading")

    # Method 3: Extract from table if Schema.org not found
    if not rates_data:
        print("Falling back to table extraction")
        tables = soup.find_all("table")
        for table in tables:
            rows = table.find_all("tr")
            for row in rows:
                cols = row.find_all(["td", "th"])
                if len(cols) >= 2:
                    first_col = cols[0].get_text(strip=True)
                    second_col = cols[1].get_text(strip=True)

                    # Extract gold rates
                    if "24K" in first_col or "999" in first_col:
                        price = re.sub(r"[^\d]", "", second_col)
                        if price:
                            rates_data.append({
                                "date": today_date,
                                "metal": "gold",
                                "category": "24K_pure",
                                "rate_per_unit": price,
                                "unit": "10_grams"
                            })
                    elif "22K" in first_col or "916" in first_col:
                        price = re.sub(r"[^\d]", "", second_col)
                        if price:
                            rates_data.append({
                                "date": today_date,
                                "metal": "gold",
                                "category": "22K_standard",
                                "rate_per_unit": price,
                                "unit": "10_grams"
                            })
                    elif "silver" in first_col.lower():
                        price = re.sub(r"[^\d]", "", second_col)
                        if price:
                            rates_data.append({
                                "date": today_date,
                                "metal": "silver",
                                "category": "silver_1kg",
                                "rate_per_unit": price,
                                "unit": "1_kg"
                            })

    if not rates_data:
        raise ValueError("Could not extract rates from the webpage")

    return rates_data, today_date


def load_existing_dates():
    """Load dates that already exist in the CSV file."""
    if not os.path.exists(OUTPUT_FILE):
        return set()

    dates = set()
    with open(OUTPUT_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if "date" in row:
                dates.add(row["date"])

    return dates


def save_rates(rates_data):
    """Append rates to CSV file."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    file_exists = os.path.exists(OUTPUT_FILE)

    with open(OUTPUT_FILE, "a", newline="", encoding="utf-8") as f:
        fieldnames = ["date", "metal", "category", "rate_per_unit", "unit"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)

        if not file_exists:
            writer.writeheader()

        for rate in rates_data:
            writer.writerow(rate)

    print(f"Rates saved to: {OUTPUT_FILE}")


def main():
    """Main function to run the crawler."""
    max_retries = 3
    retry_count = 0

    while retry_count < max_retries:
        try:
            rates_data, today_date = fetch_prices()

            print(f"\nToday's date: {today_date}")
            print(f"Extracted {len(rates_data)} rate entries")

            existing_dates = load_existing_dates()

            if today_date in existing_dates:
                print(f"\nDate {today_date} already exists in CSV. Skipping.")
                return

            save_rates(rates_data)

            print("\nRate Summary:")
            print("-" * 50)
            for rate in rates_data:
                print(f"  {rate['metal'].upper()}: {rate['category']} = Rs.{rate['rate_per_unit']} per {rate['unit']}")
            print("-" * 50)
            break

        except requests.RequestException as e:
            print(f"Network error: {e}")
            retry_count += 1
            if retry_count < max_retries:
                print("Retrying in 5 seconds...")
                time.sleep(5)
        except Exception as e:
            print(f"Error: {e}")
            break

    if retry_count == max_retries:
        print("Failed to fetch data after maximum retries")


if __name__ == "__main__":
    main()