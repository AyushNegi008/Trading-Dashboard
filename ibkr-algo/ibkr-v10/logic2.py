import time as t
from datetime import datetime, time
from ib_insync import *
import json
from multiprocessing import Process
import os

def is_market_hours():
    """Always return True for testing - modify based on your needs"""
    return True


def log_message(stock_symbol, msg):
    log_file = f"{stock_symbol}_log.txt"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {msg}\n")


def run_trading_bot(stock_symbol, settings, client_id):
    """Main trading bot function"""
    
    while not is_market_hours():
        log_message(stock_symbol, "⏳ Waiting for market hours...")
        t.sleep(60)

    ib = IB()
    ib.connect('127.0.0.1', 7497, clientId=client_id)
    
    log_message(stock_symbol, f"🔌 Connected to IB Gateway")

    currency = settings.get("currency", "USD")
    exchange = settings.get("exchange", "NASDAQ")
    initial_quantity = settings.get("buy_quantity", 1)
    time_gap = settings.get("time_gap", 1)
    buy_range = settings.get("buy_range", 0.05)
    sell_range = settings.get("sell_range", 0.10)

    # Create and qualify the contract
    contract = Stock(stock_symbol, exchange, currency)
    
    try:
        ib.qualifyContracts(contract)
        log_message(stock_symbol, f"✅ Contract qualified: {contract}")
    except Exception as e:
        log_message(stock_symbol, f"❌ Failed to qualify contract: {e}")
        ib.disconnect()
        return

    total_shares = 0
    total_cost = 0.0

    def get_price():
        """Safely get the current market price"""
        try:
            ticker = ib.reqMktData(contract, "", False, False)
            ib.sleep(2)
            price = ticker.last if ticker.last and ticker.last > 0 else ticker.close
            
            if price is None or price == 0:
                log_message(stock_symbol, f"⚠️ Invalid price received: {price}, using close price")
                price = ticker.close
            
            ib.cancelMktData(contract)
            log_message(stock_symbol, f"📊 Current price: {price}")
            return price
        except Exception as e:
            log_message(stock_symbol, f"❌ Error getting price: {e}")
            return None

    def wait_for_fill(order, timeout=60):
        """Wait for an order to be filled with timeout"""
        elapsed = 0
        while order.orderStatus.status != 'Filled' and elapsed < timeout:
            ib.sleep(1)
            elapsed += 1
            
        if order.orderStatus.status != 'Filled':
            log_message(stock_symbol, f"⚠️ Order timed out or not filled: {order.orderStatus.status}")
            return order
        return order

    def cancel_if_open(order):
        """Cancel an order if it's still open"""
        if order and order.orderStatus.status not in ["Cancelled", "Filled"]:
            try:
                ib.cancelOrder(order.order)
                log_message(stock_symbol, f"🛑 Cancelled {order.order.action} order at {order.order.lmtPrice}")
            except Exception as e:
                log_message(stock_symbol, f"⚠️ Error cancelling order: {e}")

    def trading_cycle():
        """Main trading cycle logic"""
        nonlocal total_cost, total_shares

        consecutive_buys = 0
        MAX_CONSECUTIVE_BUYS = 3

        # Get current price
        current_price = get_price()
        if current_price is None:
            log_message(stock_symbol, "❌ Cannot get price, exiting cycle")
            return

        # Calculate buy price (slightly above current for faster fill)
        buy_price = round(current_price + buy_range, 2)
        
        # Validate price is reasonable
        if buy_price <= 0 or not isinstance(buy_price, (int, float)):
            log_message(stock_symbol, f"❌ Invalid buy price calculated: {buy_price}")
            return

        log_message(stock_symbol, f"🚀 Placing initial BUY {initial_quantity} @ ${buy_price}")

        try:
            buy_order = ib.placeOrder(contract, LimitOrder("BUY", initial_quantity, buy_price, tif='Day'))
            buy_order = wait_for_fill(buy_order)
            
            if buy_order.orderStatus.status != "Filled":
                log_message(stock_symbol, f"❌ Initial BUY order was not filled: {buy_order.orderStatus.status}")
                return
            
            filled_price = buy_order.orderStatus.lastFillPrice
            filled_qty = buy_order.orderStatus.filled
            
            if filled_qty == 0:
                log_message(stock_symbol, f"❌ No shares were filled in initial buy order")
                return

            total_shares = filled_qty
            total_cost = filled_price * filled_qty
            avg_price = total_cost / total_shares

            log_message(stock_symbol, f"✅ BUY filled @ ${filled_price}, Avg Price: ${avg_price}, Qty: {filled_qty}")

        except Exception as e:
            log_message(stock_symbol, f"❌ Error placing initial buy order: {e}")
            return

        # Place limit orders for trading cycle
        current_price = get_price()
        if current_price is None:
            return

        limit_buy_price = round(current_price - buy_range, 2)
        limit_sell_price = round(avg_price + sell_range, 2)
        
        print("tradnig cycle loop")
        print(limit_buy_price, limit_sell_price)
        print()
        


        # Validate prices
        if limit_buy_price <= 0 or limit_sell_price <= 0:
            log_message(stock_symbol, f"❌ Invalid limit prices: BUY=${limit_buy_price}, SELL=${limit_sell_price}")
            return

        try:
            buy_limit_order = ib.placeOrder(contract, LimitOrder("BUY", initial_quantity, limit_buy_price, tif='Day'))
            sell_limit_order = ib.placeOrder(contract, LimitOrder("SELL", total_shares, limit_sell_price, tif='Day'))
            log_message(stock_symbol, f"📌 Placed Limit BUY @ ${limit_buy_price}, SELL @ ${limit_sell_price}")
        except Exception as e:
            log_message(stock_symbol, f"❌ Error placing limit orders: {e}")
            return

        # Main trading loop
        while True:
            if not is_market_hours():
                log_message(stock_symbol, "❌ Not in market hours, closing orders...")
                cancel_if_open(buy_limit_order)
                cancel_if_open(sell_limit_order)
                return

            ib.sleep(time_gap)

            # Check if sell order was filled
            if sell_limit_order.orderStatus.status == "Filled":
                sell_price = sell_limit_order.orderStatus.lastFillPrice
                sell_qty = sell_limit_order.orderStatus.filled
                
                log_message(stock_symbol, f"✅ SELL filled @ ${sell_price} for {sell_qty} shares")
                cancel_if_open(buy_limit_order)

                consecutive_buys = 0
                total_shares = 0
                total_cost = 0.0
                
                # Start fresh cycle
                t.sleep(1)
                trading_cycle()
                break

            # Check if buy order was filled
            elif buy_limit_order.orderStatus.status == "Filled":
                new_buy_price = buy_limit_order.orderStatus.lastFillPrice
                new_buy_qty = buy_limit_order.orderStatus.filled

                total_cost += new_buy_price * new_buy_qty
                total_shares += new_buy_qty
                avg_price = total_cost / total_shares

                consecutive_buys += 1
                log_message(stock_symbol, f"✅ ADDITIONAL BUY filled @ ${new_buy_price}, New Avg: ${avg_price}, Qty: {total_shares} (Consecutive: {consecutive_buys})")

                # If too many consecutive buys, force a sell
                if consecutive_buys >= MAX_CONSECUTIVE_BUYS:
                    log_message(stock_symbol, f"🎯 {MAX_CONSECUTIVE_BUYS} consecutive BUYS achieved! Forcing SELL...")
                    cancel_if_open(buy_limit_order)
                    cancel_if_open(sell_limit_order)
                    
                    # Get current price for market sell if needed
                    current_price = get_price()
                    if current_price is None:
                        current_price = avg_price + sell_range
                    
                    force_sell_price = round(current_price + 0.05, 2)  # Slightly above market
                    
                    try:
                        sell_limit_order = ib.placeOrder(contract, LimitOrder("SELL", total_shares, force_sell_price, tif='Day'))
                        log_message(stock_symbol, f"⏳ Waiting for force SELL at ${force_sell_price}...")
                        
                        # Wait for sell to execute
                        timeout = 300  # 5 minute timeout
                        elapsed = 0
                        while sell_limit_order.orderStatus.status != "Filled" and elapsed < timeout:
                            if not is_market_hours():
                                log_message(stock_symbol, "❌ Not in market hours, cancelling force sell...")
                                cancel_if_open(sell_limit_order)
                                return
                            ib.sleep(time_gap)
                            elapsed += time_gap
                        
                        if sell_limit_order.orderStatus.status == "Filled":
                            sell_price = sell_limit_order.orderStatus.lastFillPrice
                            log_message(stock_symbol, f"✅ Force SELL filled @ ${sell_price}")
                        else:
                            log_message(stock_symbol, f"⚠️ Force SELL not filled after timeout")
                            cancel_if_open(sell_limit_order)
                    
                    except Exception as e:
                        log_message(stock_symbol, f"❌ Error forcing sell: {e}")
                    
                    # Reset and restart
                    total_shares = 0
                    total_cost = 0.0
                    consecutive_buys = 0
                    t.sleep(1)
                    trading_cycle()
                    break

                # Normal flow: replace orders after buy
                cancel_if_open(sell_limit_order)

                current_price = get_price()
                if current_price is None:
                    continue

                limit_buy_price = round(current_price - buy_range, 2)
                limit_sell_price = round(avg_price + sell_range, 2)

                print(f"linit buy and sell = {limit_buy_price}, {limit_sell_price}")
                print()
                
                if limit_buy_price <= 0 or limit_sell_price <= 0:
                    log_message(stock_symbol, f"⚠️ Invalid prices calculated, skipping order placement")
                    continue

                try:
                    buy_limit_order = ib.placeOrder(contract, LimitOrder("BUY", initial_quantity, limit_buy_price, tif='Day'))
                    sell_limit_order = ib.placeOrder(contract, LimitOrder("SELL", total_shares, limit_sell_price, tif='Day'))
                    log_message(stock_symbol, f"🔄 New Limit BUY @ ${limit_buy_price}, SELL @ ${limit_sell_price}")
                except Exception as e:
                    log_message(stock_symbol, f"⚠️ Error replacing orders: {e}")

    # Start the trading cycle
    try:
        trading_cycle()
    except Exception as e:
        log_message(stock_symbol, f"❌ Fatal error in trading cycle: {e}")
    finally:
        ib.disconnect()
        log_message(stock_symbol, f"🔌 Disconnected from IB Gateway")


def main():
    # Use a valid NASDAQ ticker (not "IB")
    symbol = "AAPL"  # Changed from "IB" to a valid ticker
    settings = {
        "currency": "USD",
        "exchange": "NASDAQ",
        "buy_quantity": 1,
        "time_gap": 1,
        "sell_range": 0.10,
        "buy_range": 0.05
    }
    idx = 1

    run_trading_bot(symbol, settings, idx)


if __name__ == "__main__":
    main()