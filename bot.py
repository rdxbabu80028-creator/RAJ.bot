import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot
from groq import Groq

# 1. Environment Variables से सुरक्षित तरीके से Keys लेना (.strip() स्पेस हटा देगा)
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()

if not BOT_TOKEN:
    raise ValueError("Error: BOT_TOKEN Render Environment Variables mein nahi mila!")

if not GROQ_API_KEY:
    raise ValueError("Error: GROQ_API_KEY Render Environment Variables mein nahi mila!")

# 2. Bot और Groq Client शुरू करना
bot = telebot.TeleBot(BOT_TOKEN)
client = Groq(api_key=GROQ_API_KEY)

# Sneha का पर्सोना (System Prompt)
SYSTEM_PROMPT = (
    "Tumhara naam Sneha hai. Tum ek friendly, caring aur natural ladki ki tarah baat karti ho. "
    "Hamesha Hinglish (Hindi + English mix) mein chhote aur natural jawab do, bilkul ek dost ki tarah."
)

# 3. ग्रुप में नए मेंबर का स्वागत करना
@bot.message_handler(content_types=['new_chat_members'])
def welcome_new_member(message):
    for new_member in message.new_chat_members:
        if new_member.id == bot.get_me().id:
            bot.reply_to(message, "Hello sabko! Main Sneha hoon, group mein add karne ke liye thank you! ❤️")
        else:
            name = new_member.first_name
            bot.reply_to(message, f"Swagat hai {name}! Group mein khush aamdeed! 😊✨")

# 4. /start कमांड
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Hi! Main Sneha hoon. Batao aaj kya baat karni hai? 😊")

# 5. बाकी सभी मैसेज का Groq AI से जवाब देना
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    # ग्रुप में तभी रिप्लाई करे जब बॉट को टैग किया जाए या उसके मैसेज पर रिप्लाई हो (प्राइवेट चैट में हमेशा रिप्लाई करे)
    if message.chat.type in ['group', 'supergroup']:
        bot_username = bot.get_me().username
        is_replied = message.reply_to_message and message.reply_to_message.from_user.id == bot.get_me().id
        is_mentioned = message.text and f"@{bot_username}" in message.text
        if not (is_replied or is_mentioned):
            return

    try:
        bot.send_chat_action(message.chat.id, 'typing')
        user_text = message.text.replace(f"@{bot.get_me().username}", "").strip()

        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_text}
            ],
            model="llama-3.3-70b-versatile",
        )
        reply_text = chat_completion.choices[0].message.content
        bot.reply_to(message, reply_text)

    except Exception as e:
        print(f"Error generating reply: {e}")
        bot.reply_to(message, "Abhi thoda network issue lag raha hai, thodi der mein baat karte hain! 😅")

# 6. Render Web Service को चालू रखने के लिए Dummy Port Server
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Sneha Bot is running!")

def run_health_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    server.serve_forever()

if __name__ == "__main__":
    # बैकग्राउंड में वेब सर्वर चलाना
    threading.Thread(target=run_health_server, daemon=True).start()
    print("Sneha Bot chalu ho gaya hai...")
    bot.infinity_polling()
