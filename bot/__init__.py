"""Core package for the Binance Futures trading bot."""

from .client import BinanceFuturesClient
from .exceptions import (
    APIConfigurationError,
    BinanceServiceError,
    NetworkError,
    OrderPlacementError,
    TradingBotError,
    ValidationError,
)
from .orders import OrderService

__all__ = [
    "APIConfigurationError",
    "BinanceFuturesClient",
    "BinanceServiceError",
    "NetworkError",
    "OrderPlacementError",
    "OrderService",
    "TradingBotError",
    "ValidationError",
]
