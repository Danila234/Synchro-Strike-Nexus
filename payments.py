import httpx

from fastapi import APIRouter, Depends, HTTPException

from auth import get_current_user

from paypal_service import (
    get_paypal_token,
    get_paypal_order,
    create_paypal_order,
    capture_paypal_order
)

from order_service import (
    create_order,
    get_orders,
    get_order,
    complete_order,
    attach_payment_order,
    delete_order
)

from checkout_service import (
    prepare_checkout_response,
    validate_checkout
)

from payment_verification import verify_payment
from database import get_connection

router = APIRouter(prefix="/api/paypal")


def require_order(order_id, user_id):
    order = get_order(order_id, user_id)

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order


@router.get("/health")
async def paypal_health():
    try:
        await get_paypal_token()

        return {
            "status": "ok",
            "provider": "PayPal",
            "mode": "sandbox"
        }

    except (httpx.HTTPError, RuntimeError):
        raise HTTPException(
            status_code=503,
            detail="PayPal connection failed"
        )


@router.post("/orders/{product_id}", status_code=201)
def new_order(
    product_id: int,
    user=Depends(get_current_user)
):
    try:
        return create_order(user["id"], product_id)

    except ValueError:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )


@router.post("/orders/{order_id}/checkout")
async def checkout(
    order_id: int,
    user=Depends(get_current_user)
):
    order = require_order(order_id, user["id"])

    if order["status"] != "pending":
        raise HTTPException(
            status_code=409,
            detail="Order is not pending"
        )

    try:
        if order["paypal_order_id"]:
            payment = await get_paypal_order(
                order["paypal_order_id"]
            )

        else:
            payment = await create_paypal_order(order)

            if not payment.get("purchase_units"):
                payment = await get_paypal_order(
                    payment["id"]
                )

            validate_checkout(order, payment)

            try:
                attach_payment_order(
                    order_id,
                    user["id"],
                    payment["id"]
                )

            except ValueError:
                current = require_order(
                    order_id,
                    user["id"]
                )

                if current["paypal_order_id"] != payment["id"]:
                    raise

            order = require_order(
                order_id,
                user["id"]
            )

        if payment.get("status") in (
            "APPROVED",
            "COMPLETED"
        ):
            return {
                "id": order_id,
                "status": order["status"],
                "payment_status": payment["status"],
                "checkout_url": None
            }

        return prepare_checkout_response(
            order,
            payment
        )

    except (httpx.HTTPError, RuntimeError):
        raise HTTPException(
            status_code=502,
            detail="PayPal checkout unavailable"
        )

    except (ValueError, KeyError, TypeError):
        raise HTTPException(
            status_code=409,
            detail="Invalid checkout response"
        )


@router.get("/orders")
def list_orders(user=Depends(get_current_user)):
    return get_orders(user["id"])


@router.get("/orders/{order_id}")
def order_details(
    order_id: int,
    user=Depends(get_current_user)
):
    return require_order(order_id, user["id"])


@router.delete("/orders/{order_id}")
def remove_order(
    order_id: int,
    user=Depends(get_current_user)
):
    try:
        return delete_order(
            order_id,
            user["id"]
        )

    except ValueError:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )


@router.get("/orders/{order_id}/payment-status")
async def payment_status(
    order_id: int,
    user=Depends(get_current_user)
):
    order = require_order(order_id, user["id"])

    if not order["paypal_order_id"]:
        return {
            "id": order_id,
            "status": order["status"],
            "payment_status": "NOT_CREATED"
        }

    try:
        payment = await get_paypal_order(
            order["paypal_order_id"]
        )

        return {
            "id": order_id,
            "status": order["status"],
            "payment_status": payment.get("status")
        }

    except (httpx.HTTPError, RuntimeError):
        raise HTTPException(
            status_code=503,
            detail="Payment status unavailable"
        )


@router.post("/orders/{order_id}/verify")
async def verify_order(
    order_id: int,
    user=Depends(get_current_user)
):
    order = require_order(order_id, user["id"])

    if order["status"] == "completed":
        return {
            "status": "completed",
            "activation_key": order["activation_key"]
        }

    if order["status"] != "pending":
        raise HTTPException(
            status_code=409,
            detail="Invalid order status"
        )

    if not order["paypal_order_id"]:
        raise HTTPException(
            status_code=409,
            detail="PayPal order not created"
        )

    try:
        payment = await get_paypal_order(
            order["paypal_order_id"]
        )

        validate_checkout(order, payment)

        if payment.get("id") != order["paypal_order_id"]:
            raise ValueError("Payment ID mismatch")

        if payment.get("status") == "APPROVED":
            try:
                await capture_paypal_order(
                    order["paypal_order_id"]
                )

            except httpx.HTTPStatusError:
                payment = await get_paypal_order(
                    order["paypal_order_id"]
                )

                if payment.get("status") != "COMPLETED":
                    raise

            payment = await get_paypal_order(
                order["paypal_order_id"]
            )

        if payment.get("status") != "COMPLETED":
            raise HTTPException(
                status_code=409,
                detail="Payment is awaiting approval"
            )

        verified = verify_payment(order, payment)

        return complete_order(
            order_id,
            user["id"],
            verified
        )

    except (httpx.HTTPError, RuntimeError):
        raise HTTPException(
            status_code=502,
            detail="PayPal confirmation unavailable"
        )

    except (ValueError, KeyError, TypeError):
        raise HTTPException(
            status_code=409,
            detail="Payment verification failed"
        )


@router.post("/orders/{order_id}/cancel")
def cancel_order(
    order_id: int,
    user=Depends(get_current_user)
):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE orders
            SET status = 'cancelled'
            WHERE id = ?
              AND user_id = ?
              AND status = 'pending'
              AND paypal_order_id IS NULL
            """,
            (order_id, user["id"])
        )

        if cursor.rowcount != 1:
            raise HTTPException(
                status_code=409,
                detail="Order cannot be cancelled"
            )

        connection.commit()

        return {
            "id": order_id,
            "status": "cancelled"
        }

    finally:
        connection.close()