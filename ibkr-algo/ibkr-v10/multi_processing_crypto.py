import time as t
from datetime import datetime
from ib_insync import *
import json
from multiprocessing import Process
import os

from datetime import datetime, time

def is_market_hours():
    """Check if current time is between 11PM and 1:35AM (crosses midnight)"""
    current_time = datetime.now().time()
    print(f"Current time: {current_time}")
    
    start_time = time(10, 0)   
    end_time = time(14, 0)     

    if start_time > end_time:
        result = current_time >= start_time or current_time <= end_time
    else:
        result = start_time <= current_time <= end_time

    print(f"In market hours: {result}")
    # return True
    return result

def log_message(stock_symbol, msg):
    log_file = f"{stock_symbol}_log.txt"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {msg}\n")

def run_trading_bot(stock_symbol, settings, client_id):
    while not is_market_hours():
        log_message(stock_symbol, "⏳ Waiting for market hours...")
        t.sleep(60)

    ib = IB()
    ib.connect('127.0.0.1', 7497, clientId=client_id)

    currency = settings["currency"]
    exchange = settings["exchange"]
    initial_quantity = settings["buy_quantity"]
    time_gap = settings["time_gap"]
    buy_range = settings["buy_range"]
    sell_range = settings["sell_range"]

    contract = Crypto(stock_symbol, exchange, currency)
    ib.qualifyContracts(contract)

    total_shares = 0
    total_cost = 0.0

    def get_price():
        ticker = ib.reqMktData(contract, "", False, False)
        ib.sleep(2)  # increase sleep to give it time to update
        price = ticker.last or ticker.close or ticker.marketPrice()

        if price is None or price != price:  # NaN check
            log_message(stock_symbol, "⚠️ Market data not available yet. Retrying...")
            ib.cancelMktData(contract)
            ib.sleep(2)
            return get_price()  # try again recursively

        ib.cancelMktData(contract)
        return price


    def wait_for_fill(order):
        while order.orderStatus.status != 'Filled':
            ib.sleep(1)
        return order

    def cancel_if_open(order):
        if order and order.orderStatus.status not in ["Cancelled", "Filled"]:
            ib.cancelOrder(order.order)
            log_message(stock_symbol, f"🛑 Cancelled {order.order.action} order at {order.order.lmtPrice}")

    def trading_cycle():
        nonlocal total_cost, total_shares

        current_price = get_price()
        buy_price = round(current_price + buy_range, 2)
        log_message(stock_symbol, f"🚀 Placing initial BUY {initial_quantity} @ {buy_price}")

        buy_order = ib.placeOrder(contract, LimitOrder("BUY", initial_quantity, buy_price, tif="GTC"))
        buy_order = wait_for_fill(buy_order)
        filled_price = buy_order.orderStatus.lastFillPrice
        filled_qty = buy_order.orderStatus.filled

        total_shares = filled_qty
        total_cost = filled_price * filled_qty
        avg_price = total_cost / total_shares

        log_message(stock_symbol, f"✅ BUY filled @ {filled_price}, Avg Price: {avg_price}")

        current_price = get_price()
        limit_buy_price = round(current_price - buy_range, 2)
        limit_sell_price = round(avg_price + sell_range, 2)

        buy_limit_order = ib.placeOrder(contract, LimitOrder("BUY", filled_qty, limit_buy_price, tif="GTC"))
        sell_limit_order = ib.placeOrder(contract, LimitOrder("SELL", filled_qty, limit_sell_price, tif="GTC"))
        log_message(stock_symbol, f"📌 Placed Limit BUY @ {limit_buy_price}, SELL @ {limit_sell_price}")

        while True:
            if not is_market_hours():
                log_message(stock_symbol, "❌ Not in market hours...")
                cancel_if_open(buy_limit_order)
                return

            ib.sleep(time_gap)

            if sell_limit_order.orderStatus.status == "Filled":
                sell_price = sell_limit_order.orderStatus.lastFillPrice
                sell_qty = sell_limit_order.orderStatus.filled
                total_shares -= sell_qty
                total_cost -= sell_qty * avg_price

                log_message(stock_symbol, f"✅ SELL filled @ {sell_price} for {sell_qty}, Remaining: {total_shares}")
                cancel_if_open(buy_limit_order)

                total_shares = 0
                total_cost = 0.0
                trading_cycle()
                break

            elif buy_limit_order.orderStatus.status == "Filled":
                new_buy_price = buy_limit_order.orderStatus.lastFillPrice
                new_buy_qty = buy_limit_order.orderStatus.filled

                total_cost += new_buy_price * new_buy_qty
                total_shares += new_buy_qty
                avg_price = total_cost / total_shares

                log_message(stock_symbol, f"✅ ADDITIONAL BUY filled @ {new_buy_price}, New Avg: {avg_price}")
                cancel_if_open(sell_limit_order)

                current_price = get_price()
                limit_buy_price = round(current_price - buy_range, 2)
                limit_sell_price = round(avg_price + sell_range, 2)

                buy_limit_order = ib.placeOrder(contract, LimitOrder("BUY", new_buy_qty, limit_buy_price, tif="GTC"))
                sell_limit_order = ib.placeOrder(contract, LimitOrder("SELL", total_shares, limit_sell_price, tif="GTC"))
                log_message(stock_symbol, f"🔄 New Limit BUY @ {limit_buy_price}, SELL @ {limit_sell_price}")

    trading_cycle()

if __name__ == "__main__":
    with open("settings_crypto.json", "r", encoding="utf-8") as f:
        config = json.load(f)

    processes = []
    for idx, (symbol, settings) in enumerate(config.items(), start=1):
        p = Process(target=run_trading_bot, args=(symbol, settings, idx))
        p.start()
        processes.append(p)

    for p in processes:
        p.join()
