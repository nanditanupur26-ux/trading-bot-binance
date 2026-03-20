# Binance Futures Testnet — Trading Bot

A Python CLI trading bot for Binance Futures Testnet (USDT-M).

## Setup
1. Clone the repo
2. Create virtual environment: `python -m venv venv`
3. Activate: `source venv/bin/activate`
4. Install: `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and add your testnet API keys

## How to run

### Ping testnet
```
python cli.py --ping
```

### Market order
```
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Limit order
```
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 95000
```

### Stop market order
```
python cli.py --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --price 90000
```

### Check account balance
```
python cli.py --account
```

## Assumptions
- Only USDT-M Futures on Binance Testnet
- STOP_MARKET is the bonus third order type
- python-dotenv loads credentials from .env automatically

## Requirements
- Python 3.8+
- requests
- python-dotenv
