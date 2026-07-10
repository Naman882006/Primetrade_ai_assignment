"""Reusable Binance Futures Testnet client wrapper."""

from __future__ import annotations

import logging
import os
from decimal import Decimal
from pathlib import Path
from typing import Any, Optional

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from dotenv import load_dotenv
from requests.exceptions import ConnectionError as RequestsConnectionError
from requests.exceptions import RequestException
from requests.exceptions import ReadTimeout
from requests.exceptions import Timeout as RequestsTimeout

from .exceptions import APIConfigurationError, BinanceServiceError, NetworkError, ValidationError

DEFAULT_REQUEST_TIMEOUT_SECONDS = 10


class BinanceFuturesClient:
    """Thin wrapper around python-binance for Futures Testnet operations."""

    def __init__(self, logger: logging.Logger, env_file: Path) -> None:
        self._logger = logger
        self._env_file = env_file
        self._client: Optional[Client] = None
        self._exchange_symbols: Optional[set[str]] = None

    def connect(self) -> None:
        """Initialize the Binance client using environment credentials."""

        load_dotenv(dotenv_path=self._env_file)
        api_key = os.getenv("API_KEY")
        api_secret = os.getenv("API_SECRET")

        if not api_key or not api_secret:
            raise APIConfigurationError(
                "Missing API credentials. Create a .env file with API_KEY and API_SECRET."
            )

        try:
            client = Client(
                api_key=api_key,
                api_secret=api_secret,
                demo=True,
                requests_params={"timeout": DEFAULT_REQUEST_TIMEOUT_SECONDS},
            )
            self._client = client
        except Exception as exc:
            raise APIConfigurationError("Failed to initialize Binance client.") from exc

    @property
    def client(self) -> Client:
        """Return the initialized python-binance client."""

        if self._client is None:
            raise APIConfigurationError("Binance client is not initialized.")
        return self._client

    def validate_symbol(self, symbol: str) -> None:
        """Validate that the symbol exists on Binance Futures Testnet."""

        if self._exchange_symbols is None:
            self._exchange_symbols = self._fetch_exchange_symbols()

        if symbol not in self._exchange_symbols:
            raise ValidationError(f"Invalid symbol '{symbol}' for Binance Futures Testnet.")

    def futures_create_order(self, **payload: Any) -> dict[str, Any]:
        """Place an order through the Binance Futures API."""

        try:
            return self.client.futures_create_order(**payload)
        except BinanceAPIException as exc:
            self._logger.error("API error from Binance: %s", exc.message)
            raise BinanceServiceError(self._build_api_error_message(exc)) from exc
        except BinanceRequestException as exc:
            self._logger.error("Network request failure: %s", str(exc))
            raise NetworkError("Network failure while communicating with Binance.") from exc
        except (RequestsTimeout, ReadTimeout) as exc:
            self._logger.error("Timeout during Binance request: %s", str(exc))
            raise NetworkError("Request to Binance timed out.") from exc
        except RequestsConnectionError as exc:
            self._logger.error("Connection error during Binance request: %s", str(exc))
            raise NetworkError("Unable to connect to Binance.") from exc
        except RequestException as exc:
            self._logger.error("Unexpected HTTP error during Binance request: %s", str(exc))
            raise NetworkError("HTTP error while communicating with Binance.") from exc

    def _fetch_exchange_symbols(self) -> set[str]:
        """Load valid futures symbols once and cache them."""

        try:
            exchange_info = self.client.futures_exchange_info()
        except BinanceAPIException as exc:
            self._logger.error("Failed to load exchange info: %s", exc.message)
            raise BinanceServiceError(self._build_api_error_message(exc)) from exc
        except BinanceRequestException as exc:
            self._logger.error("Failed to load exchange info due to network issue: %s", str(exc))
            raise NetworkError("Network failure while fetching exchange symbols.") from exc
        except (RequestsTimeout, ReadTimeout) as exc:
            self._logger.error("Timeout while fetching exchange info: %s", str(exc))
            raise NetworkError("Request to Binance timed out while fetching symbols.") from exc
        except RequestsConnectionError as exc:
            self._logger.error("Connection error while fetching exchange info: %s", str(exc))
            raise NetworkError("Unable to connect to Binance while fetching symbols.") from exc
        except RequestException as exc:
            self._logger.error("Unexpected HTTP error while fetching exchange info: %s", str(exc))
            raise NetworkError("HTTP error while fetching exchange symbols.") from exc

        symbols = exchange_info.get("symbols", [])
        return {item["symbol"] for item in symbols if "symbol" in item}

    @staticmethod
    def decimal_to_str(value: Decimal) -> str:
        """Convert Decimal values to plain strings for API payloads."""

        return format(value.normalize(), "f")

    @staticmethod
    def _build_api_error_message(exc: BinanceAPIException) -> str:
        """Convert Binance API exceptions into user-friendly messages."""

        message = exc.message or "Unknown Binance API error."
        code = getattr(exc, "code", None)
        if code is not None:
            return f"Binance API error [{code}]: {message}"
        return f"Binance API error: {message}"
