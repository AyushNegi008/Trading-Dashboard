import streamlit as st
import json

# Load existing settings if available
def load_settings():
    try:
        with open("settings_crypto.json", "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

# Save settings to JSON
def save_settings(settings):
    with open("settings_crypto.json", "w") as file:
        json.dump(settings, file, indent=4)
    st.success("Settings saved successfully!")

# Streamlit UI
st.title("Crypto Trading Settings")
st.write("Enter Crypto trading parameters for multiple Crypto.")

settings = load_settings()

# Form to add a new stock
with st.form("stock_form"):
    stock_symbol = st.text_input("Crypto Symbol (e.g., BTC)", "").strip().upper()
    currency = st.selectbox("Currency", ["USD", "EUR", "INR", "GBP"], index=0)
    exchange = st.text_input("Exchange (e.g., NASDAQ)", "").strip().upper()
    buy_quantity = st.number_input("Buy Quantity")
    # margin_amount = st.number_input("Margin Amount", min_value=0.1, value=0.8, step=0.1)
    time_gap = st.number_input("Time Gap (seconds)", min_value=1, value=5, step=1)
    # stop_loss_time = st.number_input("Stop Loss Time (seconds)", min_value=5, value=20, step=1)
    sell_range = st.number_input("Sell Range ", min_value=0.0001, value=0.5, step=0.1)
    buy_range = st.number_input("Buy Range ", min_value=0.0001, value=0.1, step=0.1)
    
    submitted = st.form_submit_button("Add Crypto")
    if submitted and stock_symbol:
        settings[stock_symbol] = {
            "currency": currency,
            "exchange": exchange,
            "buy_quantity": buy_quantity,
            # "margin_amount": margin_amount,
            "time_gap": time_gap,
            "sell_range" : sell_range,
            "buy_range" : buy_range,
        }
        save_settings(settings)

# Display current stocks
st.subheader("Current Crypto Settings")
if settings:
    st.json(settings)
else:
    st.write("No Crypto added yet.")

# Button to clear all settings
if st.button("Clear All Settings"):
    settings = {}
    save_settings(settings)