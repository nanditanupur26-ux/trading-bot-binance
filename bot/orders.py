from __future__ import annotations
from bot.client import BinanceClient
from bot.logging_config import setup_logging

logger = setup_logging().getChild("orders")

def _fmt(raw):
    return {
        "orderId": raw.get("orderId"), "clientOrderId": raw.get("clientOrderId"),
        "symbol": raw.get("symbol"),   "side": raw.get("side"),
        "type": raw.get("type"),       "status": raw.get("status"),
        "price": raw.get("price"),     "origQty": raw.get("origQty"),
        "executedQty": raw.get("executedQty"), "avgPrice": raw.get("avgPrice"),
        "timeInForce": raw.get("timeInForce"), "raw": raw,
    }

def place_market_order(client, symbol, side, quantity):
    logger.info("[MARKET] %s %s qty=%s", symbol, side, quantity)
    result = _fmt(client.place_order(symbol=symbol, side=side,
                                     type="MARKET", quantity=quantity))
    logger.info("[MARKET] orderId=%s status=%s avgPrice=%s",
                result["orderId"], result["status"], result["avgPrice"])
    return result

def place_limit_order(client, symbol, side, quantity, price, time_in_force="GTC"):
    logger.info("[LIMIT] %s %s qty=%s price=%s", symbol, side, quantity, price)
    result = _fmt(client.place_order(symbol=symbol, side=side, type="LIMIT",
                                     quantity=quantity, price=price,
                                     timeInForce=time_in_force))
    logger.info("[LIMIT] orderId=%s status=%s", result["orderId"], result["status"])
    return result

def place_stop_market_order(client, symbol, side, quantity, stop_price):
    logger.info("[STOP_MARKET] %s %s qty=%s stop=%s", symbol, side, quantity, stop_price)
    result = _fmt(client.place_order(symbol=symbol, side=side,
                                     type="STOP_MARKET", quantity=quantity,
                                     stopPrice=stop_price))
    logger.info("[STOP_MARKET] orderId=%s status=%s", result["orderId"], result["status"])
    return result

def place_order(client, symbol, side, order_type, quantity, price=None):
    if order_type == "MARKET":
        return place_market_order(client, symbol, side, quantity)
    elif order_type == "LIMIT":
        return place_limit_order(client, symbol, side, quantity, price)
    elif order_type == "STOP_MARKET":
        return place_stop_market_order(client, symbol, side, quantity, price)
    raise ValueError(f"Unsupported order type: {order_type}")
