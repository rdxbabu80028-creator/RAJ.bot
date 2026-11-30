import os
import telebot
from groq import Groq
from flask import Flask, request

# Environment variables se keys lein
TOKEN = os.environ.get("BOT_TOKEN")
GROQ_KEY = os.environ.get("GROQ_API_KEY")

# Flask app aur bot initialize karein
app = Flask(__name__)
bot = telebot.TeleBot(TOKEN)

# Groq client (agar use kar rahe hain to)
client = Groq(api_key=GROQ_KEY)

# --- Yahan aapke saare @bot.message_handler wale functions aayenge ---
# (Aapka existing code yahan paste karein)

# Webhook route: Telegram is URL par messages bhejega
@app.route('/' + TOKEN, methods=['POST'])
def getMessage():
    json_string = request.get_data().decode('utf-8')
    update = telebot.types.Update.de_json(json_string)
    bot.process_new_updates([update])
    return "!", 200

# Health check route (Render ke liye)
@app.route('/')
def webhook():
    return "Bot is running!", 200

# Webhook set karne ke liye alag function (sirf ek baar chalana hai)
@app.route('/set_webhook')
def set_webhook():
    # Render par deploy hone ke baad, is URL ko browser mein open karein
    host_url = os.environ.get("RENDER_EXTERNAL_URL") 
    if host_url:
        bot.remove_webhook()
        bot.set_webhook(url=host_url + '/' + TOKEN)
        return "Webhook set!", 200
    return "RENDER_EXTERNAL_URL not found", 400

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
