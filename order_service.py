from database import get_connection
from store import PRODUCTS, generate_key


def ensure_hidden_orders_table(connection):
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS hidden_orders (
            user_id INTEGER NOT NULL,
            order_id INTEGER NOT NULL,
            hidden_at TEXT NOT NULL
                DEFAULT CURRENT_TIMESTAMP,

            PRIMARY KEY (user_id, order_id),

            FOREIGN KEY (user_id)
                REFERENCES users(id)
                ON DELETE CASCADE,

            FOREIGN KEY (order_id)
                REFERENCES orders(id)
                ON DELETE CASCADE
        )
        """
    )


def create_order(user_id, product_id):
    product = next(
        (p for p in PRODUCTS if p["id"] == product_id),
        None
    )

    if product is None:
        raise ValueError("Product not found")

    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO orders (
                user_id,
                product_id,
                product_name,
                price_cents,
                status
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                user_id,
                product["id"],
                product["name"],
                product["price_cents"],
                "pending"
            )
        )

        order_id = cursor.lastrowid
        connection.commit()

        return {
            "id": order_id,
            "product_name": product["name"],
            "price_cents": product["price_cents"],
            "status": "pending"
        }

    finally:
        connection.close()


def get_orders(user_id):
    connection = get_connection()

    try:
        ensure_hidden_orders_table(connection)

        rows = connection.execute(
            """
            SELECT orders.*
            FROM orders
            WHERE orders.user_id = ?
              AND NOT EXISTS (
                  SELECT 1
                  FROM hidden_orders
                  WHERE hidden_orders.order_id = orders.id
                    AND hidden_orders.user_id = orders.user_id
              )
            ORDER BY orders.id DESC
            """,
            (user_id,)
        ).fetchall()

        connection.commit()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_order(order_id, user_id):
    connection = get_connection()

    try:
        row = connection.execute(
            """
            SELECT *
            FROM orders
            WHERE id = ? AND user_id = ?
            """,
            (order_id, user_id)
        ).fetchone()

        return dict(row) if row else None

    finally:
        connection.close()


def delete_order(order_id, user_id):
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        ensure_hidden_orders_table(connection)

        order = connection.execute(
            """
            SELECT id
            FROM orders
            WHERE id = ?
              AND user_id = ?
            """,
            (order_id, user_id)
        ).fetchone()

        if order is None:
            raise ValueError("Order not found")

        connection.execute(
            """
            INSERT INTO hidden_orders (
                user_id,
                order_id
            )
            VALUES (?, ?)
            ON CONFLICT (user_id, order_id)
            DO NOTHING
            """,
            (user_id, order_id)
        )

        connection.commit()

        return {
            "id": order_id,
            "status": "deleted",
            "success": True
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def complete_order(order_id, user_id, verified_payment):
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        order = connection.execute(
            """
            SELECT *
            FROM orders
            WHERE id = ? AND user_id = ?
            """,
            (order_id, user_id)
        ).fetchone()

        if order is None:
            raise ValueError("Order not found")

        if order["status"] == "completed":
            connection.commit()

            return {
                "status": "completed",
                "activation_key": order["activation_key"]
            }

        if order["status"] != "pending":
            raise ValueError("Invalid order status")

        if (
            not order["paypal_order_id"]
            or verified_payment.get("order_id")
            != order["paypal_order_id"]
            or verified_payment.get("status") != "COMPLETED"
            or verified_payment.get("price_cents")
            != order["price_cents"]
            or verified_payment.get("currency") != "USD"
        ):
            raise ValueError("Payment verification failed")

        activation_key = generate_key()

        connection.execute(
            """
            INSERT INTO purchases (
                user_id,
                product_name,
                price_cents,
                activation_key
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                user_id,
                order["product_name"],
                order["price_cents"],
                activation_key
            )
        )

        connection.execute(
            """
            UPDATE orders
            SET status = ?, activation_key = ?
            WHERE id = ?
              AND user_id = ?
            """,
            (
                "completed",
                activation_key,
                order_id,
                user_id
            )
        )

        connection.commit()

        return {
            "status": "completed",
            "activation_key": activation_key
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def attach_payment_order(
    order_id,
    user_id,
    paypal_order_id
):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            UPDATE orders
            SET paypal_order_id = ?
            WHERE id = ?
              AND user_id = ?
              AND status = 'pending'
              AND paypal_order_id IS NULL
            """,
            (
                paypal_order_id,
                order_id,
                user_id
            )
        )

        if cursor.rowcount != 1:
            raise ValueError("Order cannot be updated")

        connection.commit()

        return get_order(order_id, user_id)

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()