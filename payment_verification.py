
from decimal import Decimal, InvalidOperation


def verify_payment(order, payment):
    try:
        if payment["id"] != order["paypal_order_id"]:
            raise ValueError("Order ID mismatch")

        if payment["status"] != "COMPLETED":
            raise ValueError("Payment is not completed")

        units = payment["purchase_units"]

        if len(units) != 1:
            raise ValueError("Invalid purchase units")

        unit = units[0]

        if unit["reference_id"] != str(order["id"]):
            raise ValueError("Order reference mismatch")

        captures = unit["payments"]["captures"]

        if len(captures) != 1:
            raise ValueError("Invalid captures")

        capture = captures[0]

        if capture["status"] != "COMPLETED":
            raise ValueError("Capture is not completed")

        amount = capture["amount"]

        if amount["currency_code"] != "USD":
            raise ValueError("Currency mismatch")

        cents = Decimal(amount["value"]) * 100

        if not cents.is_finite():
            raise ValueError("Invalid amount")

        if cents != order["price_cents"]:
            raise ValueError("Amount mismatch")

        return {
            "order_id": payment["id"],
            "status": "COMPLETED",
            "price_cents": int(cents),
            "currency": "USD"
        }

    except (KeyError, TypeError, InvalidOperation) as exc:
        raise ValueError("Invalid payment response") from exc
