# import time as t
# from datetime import datetime
# from ib_insync import *
# import json
# import sys
# import datetime as dt

# from pymongo import MongoClient

# HOST = "127.0.0.1"
# PORT = 7497

# client = MongoClient("mongodb+srv://ayush:blog123@blogapp.gs5nlsh.mongodb.net/?appName=blogapp")
# db = client["trading"]
# collection = db["bot_logs"]

# # ==============================
# # LOGGER
# # ==============================
# # def log_message(symbol, msg):
# #     log_file = f"{symbol}_log.txt"
# #     with open(log_file, "a", encoding="utf-8") as f:
# #         f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - {msg}\n")
# #     print(msg, flush=True)
# def log_message(session_id , symbol, msg, log_type="INFO", price=None, qty=None, meta=None):
#     log_data = {
#         "sessionId": f"{session_id}",
#         "symbol": symbol,
#         "type": log_type,
#         "message": msg,
#         "price": price,
#         "quantity": qty,
#         "meta": meta or {},
#         "timestamp": datetime.utcnow()
#     }

#     try:
#         collection.insert_one(log_data)
#     except Exception as e:
#         print("MongoDB Error:", e)

#     print(msg, flush=True)

# # ==============================
# # SCHEDULE CHECK
# # ==============================
# def is_within_schedule(schedule):
#     try:
#         now = dt.datetime.now()

#         current_date = now.date()
#         current_time = now.time()
#         current_day = now.strftime("%a")

#         start_date = dt.datetime.strptime(schedule["startDate"], "%Y-%m-%d").date()
#         end_date = dt.datetime.strptime(schedule["endDate"], "%Y-%m-%d").date()

#         start_time = dt.datetime.strptime(schedule["startTime"], "%H:%M").time()
#         end_time = dt.datetime.strptime(schedule["endTime"], "%H:%M").time()

#         # if not (start_date <= current_date <= end_date):
#         #     return False

#         # if current_day not in schedule["days"]:
#         #     return False

#         # if not (start_time <= current_time <= end_time):
#         #     return False

#         return True
#     except:
#         return True  # fallback safe


# # ==============================
# # SAFE PRICE FETCH
# # ==============================
# def get_price(ib, contract, symbol):
#     for _ in range(5):
#         ticker = ib.reqMktData(contract, "", False, False)
#         ib.sleep(2)

#         price = ticker.last or ticker.marketPrice() or ticker.close
#         ib.cancelMktData(contract)

#         if price and price == price:
#             return price

#         log_message(client_id , symbol, "⚠️ Price fetch failed, retrying...")
#         ib.sleep(35)

#     return None


# # ==============================
# # WAIT FOR ORDER FILL
# # ==============================
# def wait_for_fill(ib, trade):
#     while trade.orderStatus.status not in ["Filled", "Cancelled"]:
#         ib.sleep(1)
#     return trade


# # ==============================
# # CANCEL ORDER
# # ==============================
# def cancel_if_open(ib, trade, symbol):
#     if trade and trade.orderStatus.status not in ["Cancelled", "Filled"]:
#         ib.cancelOrder(trade.order)
#         log_message(client_id , symbol, f"🛑 Cancelled {trade.order.action}")


# # ==============================
# # MAIN BOT
# # ==============================
# def run_trading_bot(symbol, settings, client_id, schedule):

#     log_message(client_id , symbol, f"🚀 BOT_STARTED::{client_id}::{symbol}")

#     ib = IB()

#     while True:
#         try:
#             # ⏳ WAIT FOR SCHEDULE
#             if not is_within_schedule(schedule):
#                 log_message(client_id , symbol, "⏳ Waiting for schedule...")
#                 t.sleep(15)
#                 continue

#             # 🔌 CONNECT
#             if not ib.isConnected():
#                 ib.connect(HOST, PORT, clientId=client_id)
#                 log_message(client_id , symbol, "✅ Connected to IB")

#             currency = settings["currency"]
#             exchange = settings["exchange"]
#             qty = settings["buy_quantity"]
#             time_gap = settings["time_gap"]
#             buy_range = settings["buy_range"]
#             sell_range = settings["sell_range"]

#             contract = Stock(symbol, "SMART", currency)
#             ib.qualifyContracts(contract)

#             total_shares = 0
#             total_cost = 0.0
#             consecutive_buys = 0

#             # ==============================
#             # TRADING LOOP
#             # ==============================
#             while True:

#                 if not is_within_schedule(schedule):
#                     log_message(client_id , symbol, "⛔ Schedule ended. Resetting...")
#                     break

#                 price = get_price(ib, contract, symbol)
#                 if price is None:
#                     continue

#                 # ==============================
#                 # FIRST BUY
#                 # ==============================
#                 buy_price = round(price + buy_range, 2)

#                 log_message(client_id , symbol, f"🚀 BUY {qty} @ {buy_price}")
#                 buy_trade = ib.placeOrder(contract, LimitOrder("BUY", qty, buy_price))

#                 buy_trade = wait_for_fill(ib, buy_trade)

#                 if buy_trade.orderStatus.status != "Filled":
#                     log_message(client_id , symbol, "❌ Buy not filled")
#                     continue

#                 filled_price = buy_trade.orderStatus.lastFillPrice

#                 total_shares = qty
#                 total_cost = filled_price * qty
#                 avg_price = total_cost / total_shares

#                 log_message(client_id , symbol, f"✅ BUY filled @ {filled_price}")

#                 # ==============================
#                 # LOOP AFTER FIRST BUY
#                 # ==============================
#                 while total_shares > 0:

#                     if not is_within_schedule(schedule):
#                         log_message(client_id , symbol, "⛔ Schedule ended during trade")
#                         break

#                     price = get_price(ib, contract, symbol)
#                     if price is None:
#                         continue

#                     buy_limit_price = round(price - buy_range, 2)
#                     sell_limit_price = round(avg_price + sell_range, 2)

#                     buy_order = ib.placeOrder(contract, LimitOrder("BUY", qty, buy_limit_price))
#                     sell_order = ib.placeOrder(contract, LimitOrder("SELL", total_shares, sell_limit_price))

#                     log_message(client_id , symbol, f"📌 BUY @ {buy_limit_price}, SELL @ {sell_limit_price}")

#                     while True:
#                         ib.sleep(time_gap)

#                         # SELL FILLED
#                         if sell_order.orderStatus.status == "Filled":
#                             log_message(client_id , symbol, "💰 SELL executed")

#                             cancel_if_open(ib, buy_order, symbol)

#                             total_shares = 0
#                             total_cost = 0
#                             consecutive_buys = 0
#                             break

#                         # BUY FILLED
#                         if buy_order.orderStatus.status == "Filled":
#                             new_price = buy_order.orderStatus.lastFillPrice

#                             total_cost += new_price * qty
#                             total_shares += qty
#                             avg_price = total_cost / total_shares

#                             consecutive_buys += 1

#                             log_message(client_id , symbol, f"➕ BUY @ {new_price} | Avg: {avg_price} | Count: {consecutive_buys}")

#                             cancel_if_open(ib, sell_order, symbol)

#                             # 🚨 SAFETY EXIT
#                             if consecutive_buys >= 5:
#                                 log_message(client_id , symbol, "⚠️ Max buys reached, forcing sell")

#                                 force_sell = ib.placeOrder(
#                                     contract,
#                                     LimitOrder("SELL", total_shares, round(avg_price + sell_range, 2))
#                                 )

#                                 wait_for_fill(ib, force_sell)

#                                 total_shares = 0
#                                 total_cost = 0
#                                 consecutive_buys = 0
#                                 break

#                             break

#                     if total_shares == 0:
#                         break

#         except Exception as e:
#             log_message(client_id , symbol, f"❌ ERROR: {str(e)}")
#             ib.disconnect()
#             t.sleep(60)


# # ==============================
# # ENTRY POINT
# # ==============================
# def main():
#     if len(sys.argv) < 5:
#         print("Usage: python bot.py <session_id> <symbol> <settings_json> <schedule_json>")
#         sys.exit(1)

#     raw_session = sys.argv[1]

#     # extract number safely
#     try:
#         session_id = int(''.join(filter(str.isdigit, raw_session)))
#     except:
#         session_id = int(raw_session)

#     symbol = sys.argv[2]

#     try:
#         settings = json.loads(sys.argv[3])
#         schedule = json.loads(sys.argv[4])
#     except:
#         print("Invalid JSON input")
#         sys.exit(1)

#     run_trading_bot(symbol, settings, session_id, schedule)


# if __name__ == "__main__":
#     main()