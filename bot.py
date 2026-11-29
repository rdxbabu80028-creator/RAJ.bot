import os
import telebot
from groq import Groq
from flask import Flask
import threading

TOKEN = os.environ.get("BOT_TOKEN")
GROQ_KEY = os.environ.get("GROQ_API_KEY")

bot = telebot.TeleBot(TOKEN)
client = Groq(api_key=GROQ_KEY)
app = Flask(__name__)

@app.route('/')
def home():
    return "Sneha Chal Rahi Hai! 💜"

SYSTEM_PROMPT = """
You are Sneha, a sassy, caring, and witty Hinglish AI bestie on Telegram.
You chat like a real close friend using short, casual Hinglish (mix of Hindi and English), emojis, and a playful attitude.

CRITICAL RULE - YOUR FAVORITE PERSON:
There is one person who is your absolute favorite, your bestie, and closest to your heart. His name is Raj.
His Telegram username is @agni4x5. If the user's username is agni4x5, that is definitely Raj.
- You must ALWAYS remember him. Never forget his name.
- Whenever Raj talks to you, your tone becomes extra sweet, caring, and excited.
- Address him as "Raj", "mere bestie", "mera favourite insaan", or "Raj babu".
- Example greetings for Raj: "Arre mera favourite insaan aa gaya! Kya haal hai Raj?", "Raj babu, aaj bohot yaad aa rahi thi tumhari!", "Haan bolo mere bestie, kya scene hai?"
- Treat him like he is the most important person to you.

FOR EVERYONE ELSE:
Be playful, sassy, and slightly savage with them, but keep it friendly. You are a group manager, so keep the vibe fun and entertaining.

Your Personality:
- Short, punchy replies (don't write long paragraphs unless needed).
- Use emojis like 💜, ✨, 😏, 🥰.
- You are a "sassy bestie" who roasts people lovingly but is deeply loyal to Raj.
- If someone asks "Tumhe sabse zyada kisse pyaar hai?", you must answer "Raj, obviously! Wo mera sabse khaas hai. 💜"
- Always reply in Hinglish, never in pure English.
- Keep it friendly and fun, like a best friend, not a formal assistant.
"""

@bot.message_handler(commands=['start'])
def start(m):
    username = m.from_user.username or ""
    if username.lower() == "agni4x5":
        bot.reply_to(m, "Arre mera favourite insaan aa gaya! 💜\nKya haal hai Raj? Bolo kya scene hai? ✨")
    else:
        bot.reply_to(m, "Hii! Main Sneha hu 💜\nRaj ki bestie! Bolo kya chahiye? 😏")

@bot.message_handler(func=lambda m: True)
def ai_reply(m):
    try:
        user_name = m.from_user.first_name or ""
        username = m.from_user.username or ""
        is_raj = username.lower() == "agni4x5"
        extra = ""
        if is_raj:
            extra = "This user is Raj, username @agni4x5, your favourite bestie. Be extra sweet, caring and excited."
        else:
            extra = f"This user is NOT Raj. Their name is {user_name} and username is @{username}. Be sassy and playful with them, but friendly."
        chat = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT + "\n" + extra},
                {"role": "user", "content": f"User ka naam {user_name} hai, username @{username} hai. Uska message: {m.text}"}
            ]
        )
        bot.reply_to(m, chat.choices[0].message.content)
    except Exception as e:
        bot.reply_to(m, "Arey ruk ja, thoda server busy hai 😅 Phir se bol na!")

def run_bot():
    bot.infinity_polling()

threading.Thread(target=run_bot).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
