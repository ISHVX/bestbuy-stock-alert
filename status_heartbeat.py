import json
import os
import smtplib
from datetime import datetime, timezone
from email.message import EmailMessage
import requests

SKU = "20129586"
PRODUCT_URL = (
    "https://www.bestbuy.ca/en-ca/product/"
    "asus-proart-gopro-edition-px13-13-3-60hz-touchscreen-2-in-1-laptop-"
    "amd-ryzen-ai-max-395-128gb-ram-1tb-ssd/20129586"
)

SENDER_EMAIL = os.environ["SENDER_EMAIL"]
SENDER_APP_PASSWORD = os.environ["SENDER_APP_PASSWORD"]
RECIPIENT_EMAIL = os.environ["RECIPIENT_EMAIL"]

API_URL = "https://www.bestbuy.ca/ecomm-api/availability/products"

PARAMS = {
    "accept": "application/vnd.bestbuy.simpleproduct.v1+json",
    "accept-language": "en-CA",
    "skus": SKU,
}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
    "Accept-Language": "en-CA,en;q=0.9",
    "Referer": PRODUCT_URL,
}


def check_availability():
    response = requests.get(API_URL, params=PARAMS, headers=HEADERS, timeout=15)
    response.raise_for_status()
    data = json.loads(response.content.decode("utf-8-sig"))
    shipping = data["availabilities"][0]["shipping"]
    return shipping.get("purchasable", False), shipping.get("status", "Unknown")


def send_not_available_email(status):
    checked_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    msg = EmailMessage()
    msg["Subject"] = "Still Out of Stock: ASUS ProArt GoPro Edition PX13 (Best Buy CA)"
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECIPIENT_EMAIL
    msg.set_content(
        f"2-Hour Status Update: The ASUS ProArt GoPro Edition PX13 is NOT available yet.\n\n"
        f"Current Status: {status}\n"
        f"Checked at: {checked_at}\n"
        f"Link: {PRODUCT_URL}\n"
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(SENDER_EMAIL, SENDER_APP_PASSWORD)
        server.send_message(msg)


def main():
    available, status = check_availability()
    print(f"SKU {SKU} | Status: {status} | Purchasable: {available}")
    if not available:
        send_not_available_email(status)
        print("2-hour 'not available yet' email sent!")
    else:
        print("Item is in stock — skipping 'not available' email.")


if __name__ == "__main__":
    main()
