from __future__ import annotations
import argparse, json, sys
from bot.client import BinanceAPIError, BinanceClient
from bot.logging_config import setup_logging
from bot.orders import place_order
from bot.validators import validate_all

logger = setup_logging().getChild("cli")
D = "─" * 55

def hdr(t): print(f"\n{D}\n  {t}\n{D}")

def print_req(p):
    hdr("ORDER REQUEST")
    print(f"  Symbol : {p['symbol']}")
    print(f"  Side   : {p['side']}")
    print(f"  Type   : {p['order_type']}")
    print(f"  Qty    : {p['quantity']}")
    if p.get("price"):
        print(f"  Price  : {p['price']}")
    print(D)

def print_res(r):
    hdr("ORDER RESPONSE")
    for k in ["orderId","clientOrderId","symbol","side","type",
              "status","price","origQty","executedQty","avgPrice","timeInForce"]:
        print(f"  {k:<14}: {r.get(k)}")
    print(D)

def build_parser():
    p = argparse.ArgumentParser(prog="trading_bot")
    p.add_argument("--symbol", "-s")
    p.add_argument("--side", choices=["BUY","SELL"])
    p.add_argument("--type", "-t", dest="order_type",
                   choices=["MARKET","LIMIT","STOP_MARKET"])
    p.add_argument("--quantity", "-q", type=float)
    p.add_argument("--price", "-p", type=float, default=None)
    p.add_argument("--tif", default="GTC", choices=["GTC","IOC","FOK"])
    p.add_argument("--ping", action="store_true")
    p.add_argument("--account", action="store_true")
    p.add_argument("--api-key", default=None)
    p.add_argument("--api-secret", default=None)
    return p

def main():
    args = build_parser().parse_args()
    try:
        client = BinanceClient(api_key=args.api_key, api_secret=args.api_secret)
    except EnvironmentError as e:
        print(f"\n  ERROR: {e}\n"); sys.exit(1)

    if args.ping:
        hdr("PING TESTNET")
        if client.ping():
            print(f"  Testnet reachable. Server time: {client.get_server_time()}")
        else:
            print("  Testnet NOT reachable.")
        print(D); sys.exit(0)

    if args.account:
        hdr("ACCOUNT")
        info = client.get_account_info()
        for a in info.get("assets", []):
            if float(a.get("walletBalance", 0)) > 0:
                print(f"  {a['asset']}: wallet={a['walletBalance']} avail={a['availableBalance']}")
        print(D); sys.exit(0)

    missing = [n for n, v in [("--symbol", args.symbol), ("--side", args.side),
               ("--type", args.order_type), ("--quantity", args.quantity)] if v is None]
    if missing:
        print(f"\n  Missing args: {', '.join(missing)}\n"); sys.exit(1)

    try:
        params = validate_all(args.symbol, args.side, args.order_type,
                              args.quantity, args.price)
    except ValueError as e:
        print(f"\n  Validation error: {e}\n"); sys.exit(1)

    print_req(params)
    try:
        result = place_order(client, params["symbol"], params["side"],
                             params["order_type"], params["quantity"], params["price"])
    except BinanceAPIError as e:
        print(f"\n  API Error [{e.code}]: {e.message}\n"); sys.exit(1)
    except (ConnectionError, TimeoutError) as e:
        print(f"\n  Network Error: {e}\n"); sys.exit(1)

    print_res(result)
    print(f"\n  Order placed successfully!\n")

if __name__ == "__main__":
    main()
