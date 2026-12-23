"""Value object shared by every page that lists products."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Product:
    """A product as displayed on a page. Two equal products compare equal."""

    name: str
    description: str
    price: Decimal

    def __str__(self):
        return f"{self.name} (${self.price})"


def parse_price(text):
    """Convert text such as 'Item total: $29.99' to Decimal('29.99').

    Decimal is used because money must not suffer float rounding errors.
    """
    return Decimal(text.split("$")[-1].strip())
