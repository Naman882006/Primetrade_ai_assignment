"""Validation helpers for CLI input and order requests."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Optional

from .exceptions import ValidationError

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


@dataclass(frozen=True)
class OrderRequest:
    """Normalized order input used across the application."""

    symbol: str
    side: str
    order_type: str
    quantity: Decimal
    price: Optional[Decimal] = None


def _parse_positive_decimal(value: str, field_name: str) -> Decimal:
    """Convert a string to a positive Decimal value."""

    try:
        decimal_value = Decimal(value)
    except InvalidOperation as exc:
        raise ValidationError(f"{field_name} must be a valid numeric value.") from exc

    if decimal_value <= 0:
        raise ValidationError(f"{field_name} must be greater than 0.")

    return decimal_value


def validate_order_inputs(
    *,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str],
) -> OrderRequest:
    """Validate and normalize raw CLI input before any API call."""

    normalized_symbol = symbol.strip().upper()
    normalized_side = side.strip().upper()
    normalized_type = order_type.strip().upper()

    if not normalized_symbol:
        raise ValidationError("symbol is required.")

    if normalized_side not in VALID_SIDES:
        raise ValidationError("side must be either BUY or SELL.")

    if normalized_type not in VALID_ORDER_TYPES:
        raise ValidationError("type must be either MARKET or LIMIT.")

    normalized_quantity = _parse_positive_decimal(quantity, "quantity")

    if normalized_type == "LIMIT":
        if price is None:
            raise ValidationError("price is required for LIMIT orders.")
        normalized_price = _parse_positive_decimal(price, "price")
    else:
        normalized_price = None

    return OrderRequest(
        symbol=normalized_symbol,
        side=normalized_side,
        order_type=normalized_type,
        quantity=normalized_quantity,
        price=normalized_price,
    )
