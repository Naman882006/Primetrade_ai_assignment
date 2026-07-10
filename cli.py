"""Command-line entry point for the Binance Futures Testnet trading bot."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from colorama import Fore, Style, init

from bot.client import BinanceFuturesClient
from bot.exceptions import (
    APIConfigurationError,
    BinanceServiceError,
    NetworkError,
    OrderPlacementError,
    TradingBotError,
    ValidationError,
)
from bot.logging_config import configure_logging
from bot.orders import OrderResult, OrderService
from bot.validators import OrderRequest, validate_order_inputs


class TradingBotArgumentParser(argparse.ArgumentParser):
    """Argument parser that converts parser failures into validation errors."""

    def error(self, message: str) -> None:
        """Raise a validation error instead of exiting immediately."""

        raise ValidationError(message)


def build_parser() -> argparse.ArgumentParser:
    """Build and return the CLI argument parser."""

    parser = TradingBotArgumentParser(
        description="Place market or limit orders on Binance Futures Testnet."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair symbol, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, help="Order side: BUY or SELL")
    parser.add_argument(
        "--type",
        required=True,
        dest="order_type",
        help="Order type: MARKET or LIMIT",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity as a positive number")
    parser.add_argument("--price", help="Order price. Required for LIMIT orders only")
    return parser


def print_order_summary(order_request: OrderRequest) -> None:
    """Print the normalized order request summary."""

    print("=====================")
    print("Order Summary")
    print("=====================")
    print(f"Symbol: {order_request.symbol}")
    print(f"Side: {order_request.side}")
    print(f"Type: {order_request.order_type}")
    print(f"Quantity: {order_request.quantity}")
    print(f"Price: {order_request.price if order_request.price is not None else 'N/A'}")


def print_order_response(result: OrderResult) -> None:
    """Print the order response summary."""

    print("=====================")
    print("Order Response")
    print("=====================")
    print(f"Order ID: {result.order_id}")
    print(f"Status: {result.status}")
    print(f"Executed Quantity: {result.executed_quantity}")
    print(f"Average Price: {result.average_price}")


def print_success() -> None:
    """Print a success message using colored output when supported."""

    check_mark = "\N{CHECK MARK}"
    print(f"{Fore.GREEN}{check_mark} Order Placed Successfully{Style.RESET_ALL}")


def print_failure() -> None:
    """Print a failure message using colored output when supported."""

    ballot_x = "\N{BALLOT X}"
    print(f"{Fore.RED}{ballot_x} Order Failed{Style.RESET_ALL}")


def parse_and_validate_args(parser: argparse.ArgumentParser) -> OrderRequest:
    """Parse CLI args and validate business rules before API interaction."""

    args = parser.parse_args()
    return validate_order_inputs(
        symbol=args.symbol,
        side=args.side,
        order_type=args.order_type,
        quantity=args.quantity,
        price=args.price,
    )


def place_order(order_service: OrderService, order_request: OrderRequest) -> OrderResult:
    """Dispatch to the correct order placement method."""

    if order_request.order_type == "MARKET":
        return order_service.place_market_order(order_request)
    if order_request.order_type == "LIMIT":
        return order_service.place_limit_order(order_request)
    raise OrderPlacementError(f"Unsupported order type: {order_request.order_type}")


def handle_error(error: Exception, logger: logging.Logger) -> int:
    """Log and print expected failures without exposing stack traces."""

    if isinstance(error, TradingBotError):
        error_label = _classify_known_error(error)
        logger.error("%s: %s", error_label, str(error))
        print_failure()
        print(f"Error: {error}")
        return 1

    logger.exception("Unexpected error encountered.")
    print_failure()
    print("Error: An unexpected error occurred. Check logs/trading.log for details.")
    return 1


def _classify_known_error(error: TradingBotError) -> str:
    """Return a stable label for known application error categories."""

    if isinstance(error, ValidationError):
        return "Validation error"
    if isinstance(error, APIConfigurationError):
        return "Configuration error"
    if isinstance(error, BinanceServiceError):
        return "Binance service error"
    if isinstance(error, NetworkError):
        return "Network error"
    return "Trading bot error"


def main() -> int:
    """CLI program entry point."""

    init(autoreset=True)
    project_root = Path(__file__).resolve().parent
    logger = configure_logging(project_root)
    parser = build_parser()

    try:
        order_request = parse_and_validate_args(parser)
        print_order_summary(order_request)

        client = BinanceFuturesClient(logger=logger, env_file=project_root / ".env")
        client.connect()
        client.validate_symbol(order_request.symbol)

        order_service = OrderService(client=client, logger=logger)
        result = place_order(order_service, order_request)
        print_order_response(result)
        print_success()
        return 0
    except Exception as exc:
        return handle_error(exc, logger)


if __name__ == "__main__":
    sys.exit(main())
