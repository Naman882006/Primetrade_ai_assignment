# Simplified Trading Bot for Binance Futures Testnet

## Project Overview

This project is a production-style Python CLI application for placing `MARKET` and `LIMIT` orders on the Binance Futures Testnet (USDT-M). It is designed to be modular, interview-ready, and easy to review, with a dedicated client wrapper, validation layer, order service, and centralized logging.

The implementation uses the current `python-binance` client flow for Binance Futures demo/testnet trading.

## Features

- Binance Futures Testnet (USDT-M) support
- Market and limit order placement
- `BUY` and `SELL` order support
- `argparse`-based CLI
- Input validation before any API call
- Reusable Binance client wrapper
- Structured logging to `logs/trading.log`
- Graceful handling of validation, API, auth, timeout, and network failures
- Bonus CLI enhancement: colored success and failure output

## Folder Structure

```text
trading_bot/
|
+-- bot/
|   +-- __init__.py
|   +-- client.py
|   +-- orders.py
|   +-- validators.py
|   +-- logging_config.py
|   +-- exceptions.py
|
+-- logs/
|
+-- cli.py
+-- .env.example
+-- README.md
+-- requirements.txt
+-- .gitignore
```

## Installation

1. Ensure Python `3.12+` is installed.
2. Create and activate a virtual environment.
3. Install project dependencies.

Example:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Setup

### Create `.env`

Copy `.env.example` to `.env` and replace the placeholder values with your Binance Futures Testnet credentials:

```env
API_KEY=YOUR_KEY
API_SECRET=YOUR_SECRET
```

### Install dependencies

```bash
pip install -r requirements.txt
```

## Run Examples

### Market order example

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Limit order example

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 120000
```

## Logging

The application automatically writes logs to:

```text
logs/trading.log
```

The log file includes:

- timestamps
- log levels
- request payloads
- response payloads
- validation failures
- API errors
- network and timeout errors
- unexpected exceptions

## Assumptions

- The API keys belong to a Binance Futures Testnet account.
- The symbol exists on Binance Futures Testnet.
- The account has sufficient testnet balance and permissions for futures trading.
- Extra `--price` input for `MARKET` orders is ignored during validation and order placement.
- `LIMIT` orders require `--price`.

## Troubleshooting

- `Missing API credentials`:
  Ensure `.env` exists in the project root and contains valid `API_KEY` and `API_SECRET` values.
- `Invalid symbol`:
  Confirm the symbol is listed on Binance Futures Testnet, for example `BTCUSDT`.
- `Binance API error [-2015]`:
  The API key, secret, or permissions are invalid.
- `Insufficient balance`:
  Fund the Binance Futures Testnet wallet before placing orders.
- `Request to Binance timed out`:
  Retry after a short delay or verify your network connection.
- `Unable to connect to Binance`:
  Check your internet access and whether the testnet endpoint is reachable.

## Self Review Checklist

- Market Orders ✅
- Limit Orders ✅
- BUY/SELL ✅
- CLI ✅
- Validation ✅
- Logging ✅
- Error Handling ✅
- README ✅
- requirements.txt ✅
- .env.example ✅
- Modular Structure ✅
