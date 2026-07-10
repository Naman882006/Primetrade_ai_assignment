"""Custom exception types used across the trading bot application."""


class TradingBotError(Exception):
    """Base exception for application-specific failures."""


class ValidationError(TradingBotError):
    """Raised when CLI or business-rule validation fails."""


class APIConfigurationError(TradingBotError):
    """Raised when API credentials or configuration are missing."""


class BinanceServiceError(TradingBotError):
    """Raised when Binance returns an application-level error."""


class NetworkError(TradingBotError):
    """Raised when connectivity or timeout issues occur."""


class OrderPlacementError(TradingBotError):
    """Raised when an order cannot be placed successfully."""
