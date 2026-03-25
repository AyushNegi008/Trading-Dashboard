import time as t
from datetime import datetime
from ib_insync import *
import json

# ==============================
# CONFIG
# ==============================
HOST = "127.0.0.1"
PORT = 7497


# ==============================
# MARKET HOURS (TEMP: ALWAYS TRUE)
# ==============================
def is_market_hours():
    return True


# ==============================
# LOGGER
# ==============================
def log_message(symbol, msg):
    log_file = f"{symbol}_log.txt"
    with open(log_file, "a") as f:
        f.write(f"{datetime.now()} - {msg}\n")
    print(msg)


# ==============================
# SAFE PRICE FETCH
# ==============================
def get_price(ib, contract, symbol):
    for _ in range(5):
        ticker = ib.reqMktData(contract, "", False, False)
        ib.sleep(2)

        price = ticker.last or ticker.marketPrice() or ticker.close
        ib.cancelMktData(contract)

        if price and price == price:  # not None / NaN
            return price

        log_message(symbol, "⚠️ Price fetch failed, retrying...")
        ib.sleep(1)

    return None


# ==============================
# WAIT FOR ORDER FILL
# ==============================
def wait_for_fill(ib, trade):
    while trade.orderStatus.status not in ["Filled", "Cancelled"]:
        ib.sleep(1)
    return trade


# ==============================
# CANCEL ORDER
# ==============================
def cancel_if_open(ib, trade, symbol):
    if trade and trade.orderStatus.status not in ["Cancelled", "Filled"]:
        ib.cancelOrder(trade.order)
        log_message(symbol, f"🛑 Cancelled {trade.order.action}")


# ==============================
# MAIN BOT
# ==============================
def run_trading_bot(symbol, settings, client_id):
    ib = IB()

    # 🔁 Auto reconnect loop
    while True:
        try:
            if not ib.isConnected():
                ib.connect(HOST, PORT, clientId=client_id)
                log_message(symbol, "✅ Connected to IB")

            currency = settings["currency"]
            exchange = settings["exchange"]
            qty = settings["buy_quantity"]
            time_gap = settings["time_gap"]
            buy_range = settings["buy_range"]
            sell_range = settings["sell_range"]

            # ✅ FIXED CONTRACT
            contract = Stock(symbol, "SMART", currency, primaryExchange="NASDAQ")
            ib.qualifyContracts(contract)

            total_shares = 0
            total_cost = 0.0
            consecutive_buys = 0

            # ==============================
            # TRADING LOOP
            # ==============================
            while True:
                if not is_market_hours():
                    log_message(symbol, "⏳ Waiting for market hours...")
                    ib.sleep(60)
                    continue

                # 🔹 GET PRICE
                price = get_price(ib, contract, symbol)
                if price is None:
                    continue

                buy_price = round(price + buy_range, 2)

                log_message(symbol, f"🚀 BUY {qty} @ {buy_price}")
                buy_trade = ib.placeOrder(contract, LimitOrder("BUY", qty, buy_price))

                buy_trade = wait_for_fill(ib, buy_trade)

                if buy_trade.orderStatus.status != "Filled":
                    log_message(symbol, "❌ Buy not filled")
                    continue

                filled_price = buy_trade.orderStatus.lastFillPrice
                total_shares = qty
                total_cost = filled_price * qty
                avg_price = total_cost / total_shares

                log_message(symbol, f"✅ BUY filled @ {filled_price}")

                # ==============================
                # LOOP AFTER FIRST BUY
                # ==============================
                while True:
                    price = get_price(ib, contract, symbol)
                    if price is None:
                        continue

                    buy_limit_price = round(price - buy_range, 2)
                    sell_limit_price = round(avg_price + sell_range, 2)

                    buy_order = ib.placeOrder(contract, LimitOrder("BUY", qty, buy_limit_price))
                    sell_order = ib.placeOrder(contract, LimitOrder("SELL", total_shares, sell_limit_price))

                    log_message(symbol, f"📌 BUY @ {buy_limit_price}, SELL @ {sell_limit_price}")

                    while True:
                        ib.sleep(time_gap)

                        # SELL FILLED
                        if sell_order.orderStatus.status == "Filled":
                            log_message(symbol, "💰 SELL executed")

                            cancel_if_open(ib, buy_order, symbol)

                            total_shares = 0
                            total_cost = 0
                            consecutive_buys = 0
                            break

                        # BUY FILLED
                        if buy_order.orderStatus.status == "Filled":
                            new_price = buy_order.orderStatus.lastFillPrice

                            total_cost += new_price * qty
                            total_shares += qty
                            avg_price = total_cost / total_shares

                            consecutive_buys += 1

                            log_message(symbol, f"➕ BUY @ {new_price} | Avg: {avg_price} | Count: {consecutive_buys}")

                            cancel_if_open(ib, sell_order, symbol)

                            # 🚨 SAFETY EXIT
                            if consecutive_buys >= 5:
                                log_message(symbol, "⚠️ Max buys reached, forcing sell")

                                force_sell = ib.placeOrder(
                                    contract,
                                    LimitOrder("SELL", total_shares, round(avg_price + sell_range, 2))
                                )

                                wait_for_fill(ib, force_sell)

                                total_shares = 0
                                total_cost = 0
                                consecutive_buys = 0
                                break

                            break

                    if total_shares == 0:
                        break

        except Exception as e:
            log_message(symbol, f"❌ ERROR: {str(e)}")
            ib.disconnect()
            t.sleep(5)


# ==============================
# ENTRY POINT
# ==============================
def main():
    symbol = "AAPL"  # ✅ FIXED
    settings = {
        "currency": "USD",
        "exchange": "SMART",
        "buy_quantity": 1,
        "time_gap": 1,
        "sell_range": 0.1,
        "buy_range": 0.3
    }

    client_id = 2

    run_trading_bot(symbol, settings, client_id)


if __name__ == "__main__":
    main()