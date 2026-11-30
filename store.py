
import secrets

from fastapi import APIRouter

router = APIRouter(prefix="/api")


PRODUCTS = [
    {
        "id": 1,
        "name": "Arctic Skin",
        "type": "Character Skin",
        "price_cents": 499,
        "color": "#00d9ff",
        "symbol": "A"
    },
    {
        "id": 2,
        "name": "Crimson Skin",
        "type": "Character Skin",
        "price_cents": 499,
        "color": "#ff3655",
        "symbol": "C"
    },
    {
        "id": 3,
        "name": "Nexus Sticker",
        "type": "Sticker",
        "price_cents": 99,
        "color": "#e4e4e4",
        "symbol": "N"
    }
]


def generate_key():
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

    groups = [
        "".join(
            secrets.choice(alphabet)
            for _ in range(5)
        )
        for _ in range(3)
    ]

    return "NEXUS-" + "-".join(groups)


@router.get("/products")
def get_products():
    return PRODUCTS
    