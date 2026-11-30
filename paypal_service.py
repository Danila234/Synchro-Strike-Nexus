
import os
import httpx

from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

CLIENT_ID = os.getenv("PAYPAL_CLIENT_ID")
CLIENT_SECRET = os.getenv("PAYPAL_CLIENT_SECRET")

BASE_URL = "https://api-m.sandbox.paypal.com"
FRONTEND_URL = "http://localhost:5173"


async def get_paypal_token():
    if not CLIENT_ID or not CLIENT_SECRET:
        raise RuntimeError("PayPal credentials are missing")

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            f"{BASE_URL}/v1/oauth2/token",
            auth=(CLIENT_ID, CLIENT_SECRET),
            data={"grant_type": "client_credentials"}
        )

        response.raise_for_status()

        return response.json()["access_token"]


async def paypal_request(
    method,
    path,
    payload=None,
    request_id=None
):
    token = await get_paypal_token()

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Prefer": "return=representation"
    }

    if request_id:
        headers["PayPal-Request-Id"] = request_id

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.request(
            method,
            f"{BASE_URL}{path}",
            headers=headers,
            json=payload
        )

        response.raise_for_status()

        return response.json()


async def get_paypal_order(paypal_order_id):
    return await paypal_request(
        "GET",
        f"/v2/checkout/orders/{paypal_order_id}"
    )


def build_order_payload(order):
    order_id = order["id"]
    cents = order["price_cents"]

    amount = f"{cents // 100}.{cents % 100:02d}"

    return {
        "intent": "CAPTURE",

        "purchase_units": [
            {
                "reference_id": str(order_id),
                "description": order["product_name"],
                "amount": {
                    "currency_code": "USD",
                    "value": amount
                }
            }
        ],

        "payment_source": {
            "paypal": {
                "experience_context": {
                    "brand_name": "Synchro-Strike Nexus",
                    "shipping_preference": "NO_SHIPPING",
                    "user_action": "PAY_NOW",
                    "return_url": (
                        f"{FRONTEND_URL}/payment/result"
                        f"?order_id={order_id}"
                    ),
                    "cancel_url": (
                        f"{FRONTEND_URL}/payment/result"
                        f"?order_id={order_id}&cancelled=1"
                    )
                }
            }
        }
    }


async def create_paypal_order(order):
    return await paypal_request(
        "POST",
        "/v2/checkout/orders",
        payload=build_order_payload(order),
        request_id=f"nexus-order-{order['id']}"
    )


async def capture_paypal_order(paypal_order_id):
    return await paypal_request(
        "POST",
        f"/v2/checkout/orders/{paypal_order_id}/capture",
        payload={},
        request_id=f"capture-{paypal_order_id}"
    )
