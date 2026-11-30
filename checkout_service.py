
from decimal import Decimal, InvalidOperation
from urllib.parse import urlparse


def get_checkout_url(payment):
    for link in payment.get("links", []):
        if link.get("rel") not in ("approve", "payer-action"):
            continue

        url = link.get("href", "")
        parsed = urlparse(url)

        if (
            parsed.scheme == "https"
            and parsed.hostname == "www.sandbox.paypal.com"
            and parsed.username is None
            and parsed.password is None
        ):
            return url

    raise ValueError("Sandbox checkout URL not found")


def validate_checkout(order, payment):
    try:
        units = payment["purchase_units"]

        if len(units) != 1:
            raise ValueError("Invalid purchase units")

        unit = units[0]
        amount = unit["amount"]

        if unit["reference_id"] != str(order["id"]):
            raise ValueError("Order reference mismatch")

        if amount["currency_code"] != "USD":
            raise ValueError("Currency mismatch")

        cents = Decimal(amount["value"]) * 100

        if cents != order["price_cents"]:
            raise ValueError("Amount mismatch")

        if not payment.get("id"):
            raise ValueError("Payment ID missing")

    except (KeyError, TypeError, InvalidOperation):
        raise ValueError("Invalid checkout response")


def prepare_checkout_response(order, payment):
    validate_checkout(order, payment)

    return {
        "id": order["id"],
        "product_name": order["product_name"],
        "price_cents": order["price_cents"],
        "status": order["status"],
        "paypal_order_id": payment["id"],
        "checkout_url": get_checkout_url(payment),
        "mode": "sandbox"
    }
