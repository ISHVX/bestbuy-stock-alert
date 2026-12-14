import json
import os
import smtplib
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
    if not response.ok:
        print(f"HTTP {response.status_code}: {response.text[:300]}")
        response.raise_for_status()
    data = json.loads(response.content.decode("utf-8-sig"))
    shipping = data["availabilities"][0]["shipping"]
    return shipping.get("purchasable", False), shipping.get("status", "Unknown")


def send_email(status):
    msg = EmailMessage()
    msg["Subject"] = "IN STOCK: ASUS ProArt GoPro Edition PX13 (Best Buy CA)"
    msg["From"] = SENDER_EMAIL
    msg["To"] = RECIPIENT_EMAIL
    msg.set_content(
        f"The ASUS ProArt GoPro Edition PX13 is now available!\n\n"
        f"Status: {status}\n"
        f"Link: {PRODUCT_URL}\n"
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(SENDER_EMAIL, SENDER_APP_PASSWORD)
        server.send_message(msg)


def main():
    available, status = check_availability()
    print(f"SKU {SKU} | Status: {status} | Purchasable: {available}")
    if available:
        send_email(status)
        print("Notification email sent!")


if __name__ == "__main__":
    main()
