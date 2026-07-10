"""Order service abstractions for market and limit order placement."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

from .client import BinanceFuturesClient
from .exceptions import OrderPlacementError
from .validators import OrderRequest

TIME_IN_FORCE_GTC = "GTC"
ORDER_RESPONSE_TYPE_RESULT = "RESULT"


@dataclass(frozen=True)
class OrderResult:
    """Structured order response used by the CLI layer."""

    order_id: str
    status: str
    executed_quantity: str
    average_price: str
    raw_response: dict[str, Any]


class OrderService:
    """Encapsulates order creation workflows."""

    def __init__(self, client: BinanceFuturesClient, logger: logging.Logger) -> None:
        self._client = client
        self._logger = logger

    def place_market_order(self, order_request: OrderRequest) -> OrderResult:
        """Place a market order on Binance Futures Testnet."""

        payload = {
            "symbol": order_request.symbol,
            "side": order_request.side,
            "type": order_request.order_type,
            "quantity": self._client.decimal_to_str(order_request.quantity),
            "newOrderRespType": ORDER_RESPONSE_TYPE_RESULT,
        }
        return self._execute_order(payload)

    def place_limit_order(self, order_request: OrderRequest) -> OrderResult:
        """Place a limit order on Binance Futures Testnet."""

        if order_request.price is None:
            raise OrderPlacementError("LIMIT order requests must include a price.")

        payload = {
            "symbol": order_request.symbol,
            "side": order_request.side,
            "type": order_request.order_type,
            "quantity": self._client.decimal_to_str(order_request.quantity),
            "price": self._client.decimal_to_str(order_request.price),
            "timeInForce": TIME_IN_FORCE_GTC,
            "newOrderRespType": ORDER_RESPONSE_TYPE_RESULT,
        }
        return self._execute_order(payload)

    def _execute_order(self, payload: dict[str, Any]) -> OrderResult:
        """Submit an order request and normalize the response."""

        self._logger.info("Order request payload: %s", payload)
        response = self._client.futures_create_order(**payload)
        self._logger.info("Order response payload: %s", response)
        return self._build_order_result(response)

    @staticmethod
    def _build_order_result(response: dict[str, Any]) -> OrderResult:
        """Extract a small structured response for display."""

        average_price = _extract_average_price(response)
        return OrderResult(
            order_id=str(response.get("orderId", "N/A")),
            status=str(response.get("status", "UNKNOWN")),
            executed_quantity=str(response.get("executedQty", "0")),
            average_price=average_price,
            raw_response=response,
        )


def _extract_average_price(response: dict[str, Any]) -> str:
    """Derive an average price from the Binance order response."""

    executed_quantity = _to_decimal(response.get("executedQty"))
    if executed_quantity <= 0:
        return "N/A"

    avg_price = response.get("avgPrice")
    if _to_decimal(avg_price) > 0:
        return str(avg_price)

    cum_quote = _to_decimal(response.get("cumQuote"))
    if cum_quote > 0:
        return _decimal_to_str(cum_quote / executed_quantity)

    price = response.get("price")
    if price not in (None, ""):
        decimal_price = _to_decimal(price)
        if decimal_price > 0:
            return str(price)

    return "N/A"


def _to_decimal(value: Any) -> Decimal:
    """Safely convert Binance response values to Decimal for comparisons."""

    try:
        return Decimal(str(value))
    except Exception:
        return Decimal("0")


def _decimal_to_str(value: Decimal) -> str:
    """Convert Decimal values into plain strings for CLI display."""

    return format(value.normalize(), "f")
