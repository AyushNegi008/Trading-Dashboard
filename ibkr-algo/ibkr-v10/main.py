import time
import json
from ib_insync import *


# Load configuration from JSON file
with open("settings.json", "r") as file:
    config = json.load(file)
    stock_symbol, params = next(iter(config.items()))  # Extract the first stock

# Extract parameters
currency = params["currency"]
exchange = params["exchange"]
buy_quantity = params["buy_quantity"]
margin_amount = params["margin_amount"]
time_gap = params["time_gap"]
stop_loss_time = params["stop_loss_time"]

# Connect to Interactive Brokers
ib = IB()
ib.connect("127.0.0.1", 7497, clientId=2)  # Paper Trading Port
# contract = Stock('NVDA', 'NASDAQ', 'USD')
# details = ib.reqContractDetails(contract)
# print(details[0].liquidHours)


# Define stock contract
contract = Stock(stock_symbol, exchange, currency)
ib.qualifyContracts(contract)

# Function to get current stock price
def get_stock_price():
    ticker = ib.reqMktData(contract, "", False, False)
    ib.sleep(1)
    return ticker.last if ticker.last else ticker.close

# Trading Logic
previous_price = get_stock_price()
print(f"🟢 Initial Price of {stock_symbol}: {previous_price}")
print()

while True:
    current_price = get_stock_price()
    print(f"📈 Previous Price: {previous_price}")
    print(f"📈 Current Price: {current_price}")

    if current_price > previous_price:  # Buy Condition
        print("✅ Buying Stock...")

        # buy_order = MarketOrder("BUY", buy_quantity)
        # trade_buy = ib.placeOrder(contract, buy_order)
        # ib.sleep(2)

        buy_filled = False
        buy_order = MarketOrder("BUY", buy_quantity) 
        trade_buy = ib.placeOrder(contract, buy_order)
        while not buy_filled:
            print(trade_buy.orderStatus.status)
            if trade_buy.orderStatus.status == "Filled":
                buy_filled = True
                buying_price = current_price
                print(f"✅ Buy Filled at: {buying_price}")
            else:
                print("⏳ Waiting for Buy Order to be Filled...")
                ib.sleep(1)

        if trade_buy.orderStatus.status in ("Filled", "Submitted"):
            buying_price = current_price
            selling_price = buying_price + margin_amount
            print(f"✅ Buy Filled at: {buying_price}, Placing Limit Sell at: {selling_price}")

            sell_order = LimitOrder("SELL", buy_quantity, selling_price)
            trade_sell = ib.placeOrder(contract, sell_order)
            start_time = time.time()
            market_sell_executed = False

            while trade_sell.orderStatus.status not in ("Filled", "Cancelled"):
                elapsed_time = time.time() - start_time
                current_price = get_stock_price()
                print(f"⏳ Sell order pending... {elapsed_time:.2f}s elapsed")

                # Stop-loss condition
                loss_threshold = (current_price * buy_quantity - buying_price * buy_quantity) < -20
                if elapsed_time >= stop_loss_time or loss_threshold:
                    print("⚠️ Stop-loss triggered! Cancelling limit order and selling at market price.")
                    ib.cancelOrder(trade_sell.order)  # Cancel the limit order first
                    market_sell = MarketOrder("SELL", buy_quantity)
                    trade_market_sell = ib.placeOrder(contract, market_sell)
                    market_sell_executed = True

                    # Wait for market sell to execute
                    while trade_market_sell.orderStatus.status not in ("Filled", "Cancelled"):
                        print("⏳ Waiting for market sell to be filled...")
                        ib.sleep(2)
                        trade_market_sell = ib.orders()[-1]

                    if trade_market_sell.orderStatus.status == "Filled":
                        print("✅ Market sell executed successfully.")
                        break  # Exit sell loop

                # If limit sell order is filled before stop-loss
                if trade_sell.orderStatus.status == "Filled":
                    print("✅ Limit sell order executed successfully.")
                    break  # Exit sell loop

                ib.sleep(2)

    previous_price = current_price  # Update previous price
    print(f"⏳ Waiting for {time_gap} seconds before next check...\n")
    time.sleep(time_gap)

