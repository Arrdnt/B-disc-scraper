import requests
import time
import statistics
from datetime import datetime

# Webhook URL untuk Discord (ganti dengan URL webhook kamu)
WEBHOOK_URL = "https://discord.com/api/webhooks/1306228315350241330/8LVU9zmbCupzm3GR-DIO65oCU-JalDkp8mUmVUhD5KMwdjhArP3BNsoG2aD-Ntku-Da3"

# Fungsi untuk mendapatkan data historis BTC dengan rentang lebih panjang (misalnya 365 hari)
def get_bitcoin_historical_data(days=365):
    try:
        response = requests.get(
            f"https://api.coingecko.com/api/v3/coins/bitcoin/market_chart",
            params={"vs_currency": "usd", "days": days}
        )
        response.raise_for_status()
        prices = [point[1] for point in response.json()["prices"]]
        return prices
    except Exception as e:
        print(f"⚠️ Error fetching historical data: {e}")
        return []

# Fungsi untuk mendapatkan harga BTC saat ini
def get_bitcoin_price():
    try:
        response = requests.get("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd")
        response.raise_for_status()
        price = response.json()["bitcoin"]["usd"]
        return price
    except Exception as e:
        print(f"⚠️ Error fetching Bitcoin price: {e}")
        return None

# Fungsi untuk menentukan status berdasarkan posisi harga terhadap data historis
def determine_status(price, historical_data):
    if not historical_data:
        return "Data not available"
    
    # Hitung rata-rata 365 hari dan deviasi standar
    avg_long_term = statistics.mean(historical_data)
    stddev_long_term = statistics.stdev(historical_data)
    
    # Tentukan status berdasarkan harga terhadap rata-rata dan deviasi standar
    if price < avg_long_term - (2 * stddev_long_term):
        return "Fire Sale"
    elif avg_long_term - (2 * stddev_long_term) <= price < avg_long_term - stddev_long_term:
        return "Buy!"
    elif avg_long_term - stddev_long_term <= price <= avg_long_term + stddev_long_term:
        return "HODL"
    elif avg_long_term + stddev_long_term < price <= avg_long_term + (2 * stddev_long_term):
        return "Is this a Bubble?"
    else:
        return "Sell. Seriously, SELL."

# Fungsi untuk mengupdate pesan di Discord menggunakan webhook
def update_discord_message(message_id, price, status):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    message_content = {
        "content": f"**BITCOIN**\nPrice : ${price}\nStatus : {status}",
        "embeds": [
            {
                "footer": {"text": f"Last updated: {timestamp}"}
            }
        ]
    }
    
    response = requests.patch(f"{WEBHOOK_URL}/messages/{message_id}", json=message_content)
    if response.status_code == 200:
        print(f"✅ Message updated successfully at {timestamp}")
    else:
        print(f"⚠️ Failed to update message: {response.status_code} - {response.text}")

# Fungsi utama untuk menjalankan pembaruan setiap beberapa menit
def run_bot():
    # Ambil data historis 365 hari pertama kali
    historical_data = get_bitcoin_historical_data(days=365)
    price = get_bitcoin_price()
    status = determine_status(price, historical_data)
    
    if price is not None:
        initial_message = {
            "content": f"**BITCOIN**\n <a:moneydet:1280302291252936797>Price : ${price}\n <a:SHRules:1269199498320809996>Status : {status}",
            "embeds": [
                {
                    "footer": {"text": "Last updated: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
                }
            ]
        }
        response = requests.post(WEBHOOK_URL, json=initial_message)
        if response.status_code == 200:
            message_id = response.json()["id"]
            print(f"✅ Initial message sent. Message ID: {message_id}")
        else:
            print(f"⚠️ Failed to send initial message: {response.status_code} - {response.text}")
            return

        # Update loop setiap 9 menit
        while True:
            time.sleep(9 * 60)  # Tunggu 9 menit
            # Perbarui harga dan status
            price = get_bitcoin_price()
            historical_data = get_bitcoin_historical_data(days=365)
            status = determine_status(price, historical_data)
            if price is not None:
                update_discord_message(message_id, price, status)
    else:
        print("⚠️ Gagal mendapatkan harga BTC awal.")

# Jalankan bot
run_bot()
