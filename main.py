import os
import telebot
import datetime
import pytz
from countryinfo import CountryInfo
from flask import Flask
import threading

# ⚠️ توکن ربات خود را اینجا جایگزین کنید
TOKEN = '8772573584:AAGuJBDot7B0FcHv0hXa5nm900qYmr-K36M'
bot = telebot.TeleBot(TOKEN)

app = Flask(__name__)
@app.route('/')
def home():
    return "Country Bot is running!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def get_country_info(country_name):
    try:
        c = CountryInfo(country_name)
        data = c.info()
    except Exception:
        return f"❌ اطلاعاتی برای «{country_name}» پیدا نشد.\nلطفاً نام کشور را به انگلیسی وارد کنید (مثلاً: Iran)."

    capital = data.get('capital', 'نامشخص')
    population = data.get('population', 'نامشخص')
    currencies = data.get('currencies', [])
    currency = currencies[0] if currencies else 'نامشخص'

    timezones = data.get('timezoneNames', [])
    if not timezones:
        local_time = "نامشخص"
    else:
        tz_name = timezones[0]
        try:
            tz = pytz.timezone(tz_name)
            local_time = datetime.datetime.now(tz).strftime("%Y-%m-%d ساعت %H:%M")
        except Exception:
            local_time = "خطا در محاسبه زمان"

    result = f"🌍 کشور: {country_name.capitalize()}\n"
    result += f"🏛️ پایتخت: {capital}\n"
    result += f"👥 جمعیت: {population:,}\n" if isinstance(population, int) else f"👥 جمعیت: {population}\n"
    result += f"💰 واحد پول: {currency}\n"
    result += f"🕒 ساعت محلی: {local_time}"
    return result

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "سلام! 👋\nنام یک کشور را به انگلیسی بفرست (مثلاً Iran).")

@bot.message_handler(func=lambda message: True)
def handle_country(message):
    msg = bot.reply_to(message, "🔍 در حال جستجو...")
    info = get_country_info(message.text.strip())
    bot.edit_message_text(chat_id=message.chat.id, message_id=msg.message_id, text=info)

if __name__ == "__main__":
    threading.Thread(target=run_flask).start()
    print("✅ ربات روشن شد!")
    bot.infinity_polling()
