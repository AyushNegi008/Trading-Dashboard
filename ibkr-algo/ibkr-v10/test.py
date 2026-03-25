from ib_insync import IB, Stock, MarketOrder

ib = IB()
ib.connect('127.0.0.1', 7497, clientId=2)  # Connect to IB Gateway or TWS

contract = Stock('AAPL', 'SMART', 'USD')  # Define stock contract
buy_order = MarketOrder("BUY", 2)  # Create a buy market order

trade = ib.placeOrder(contract, buy_order) 
while trade.orderStatus.status not in ("Filled", "Cancelled"):
    ib.sleep(1)
print(trade.orderStatus.lastFillPrice)