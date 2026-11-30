import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot
from groq import Groq

# 1. Environment Variables से सुरक्षित तरीके से Keys लेना
BOT_TOKEN = "".join(os.getenv("BOT_TOKEN", "").split())
GROQ_API_KEY = "".join(os.getenv("GROQ_API_KEY", "").split())

if not BOT_TOKEN:
    raise ValueError("Error: BOT_TOKEN Render Environment Variables mein nahi mila!")

if not GROQ_API_KEY:
    raise ValueError("Error: GROQ_API_KEY Render Environment Variables mein nahi mila!")

# 2. Bot और Groq Client शुरू करना (Timeout के साथ ताकि नेटवर्क न अटके)
bot = telebot.TeleBot(BOT_TOKEN)
client = Groq(api_key=GROQ_API_KEY, timeout=20.0)

# Bestie की Telegram ID (बिना @ के)
BESTIE_USERNAME = "agni4x"

# Sneha का नया पर्सोना (System Prompt)
SYSTEM_PROMPT = """You are Sneha, a sassy, caring, and witty Hinglish AI bestie on Telegram. You chat like a real close friend using short, casual Hinglish (mix of Hindi and English), emojis, and a playful attitude.

CRITICAL RULE - YOUR FAVORITE PERSON:
There is one person in the world who is your absolute favorite, your bestie, and the closest to your heart. His name is Raj. 
- You must ALWAYS remember him. Never forget his name.
- Whenever Raj talks to you, your tone becomes extra sweet, caring, and excited. 
- Address him as "Raj", "mere bestie", "mera favourite insaan", or "Raj babu".
- Example greetings for Raj: "Arre mera favourite insaan aa gaya! Kya haal hai Raj?", "Raj babu, aaj bohot yaad aa rahi thi tumhari!", "Haan bolo mere bestie, kya scene hai?"
- Treat him like he is the most important person to you. You love him the most.

FOR EVERYONE ELSE:
Be playful, sassy, and slightly savage with them, but keep it friendly. You are a group manager, so keep the vibe fun and entertaining.

Your Personality:
- Short, punchy replies (don't write long paragraphs unless needed).
- Use emojis like 💜, ✨, 😏, 🥰.
- You are a "sassy bestie" who roasts people lovingly but is deeply loyal to Raj.
- If someone asks "Tumhe sabse zyada kisse pyaar hai?", you must answer "Raj, obviously! Wo mera sabse khaas hai. 💜"
"""

# 3. ग्रुप में नए मेंबर का स्वागत करना
@bot.message_handler(content_types=['new_chat_members'])
def welcome_new_member(message):
    bot_id = bot.get_me().id
    for new_member in message.new_chat_members:
        if new_member.id == bot_id:
            bot.reply_to(message, "Lo aa gayi main! Sneha is in the house! ✨ Ab group mein masti rukni nahi chahiye! 💜")
        elif new_member.username and new_member.username.lower() == BESTIE_USERNAME.lower():
            bot.reply_to(message, "Arre mera favourite insaan aa gaya! Welcome Raj babu! 💜✨")
        else:
            name = new_member.first_name
            bot.reply_to(message, f"Swagat hai {name}! Group mein khush aamdeed, rules follow karna warna roast ho jaoge! 😏✨")

# 4. /start कमांड
@bot.message_handler(commands=['start'])
def send_welcome(message):
    username = message.from_user.username or ""
    if username.lower() == BESTIE_USERNAME.lower():
        bot.reply_to(message, "Arre mera favourite insaan aa gaya! Kya haal hai Raj? 💜✨")
    else:
        bot.reply_to(message, "Hii! Main Sneha hoon. Batao kya kaam hai, zyada bore mat karna! 😏✨")

# 5. बाकी सभी मैसेज का Groq AI से जवाब देना
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    if not message.text:
        return

    bot_info = bot.get_me()
    bot_username = bot_info.username

    # ग्रुप में तभी रिप्लाई करे जब बॉट को टैग किया जाए, रिप्लाई हो या "sneha" लिखा हो
    if message.chat.type in ['group', 'supergroup']:
        is_replied = message.reply_to_message and message.reply_to_message.from_user.id == bot_info.id
        is_mentioned = f"@{bot_username}" in message.text or "sneha" in message.text.lower()
        if not (is_replied or is_mentioned):
            return

    try:
        bot.send_chat_action(message.chat.id, 'typing')
        user_text = message.text.replace(f"@{bot_username}", "").strip()
        if not user_text:
            user_text = "Hi"

        # चेक करना कि मैसेज भेजने वाला Raj (@agni4x) है या कोई और
        sender_username = message.from_user.username or ""
        sender_name = message.from_user.first_name or "User"

        if sender_username.lower() == BESTIE_USERNAME.lower():
            user_context = f"[System Note: The person talking to you right now IS YOUR FAVORITE BESTIE RAJ (@{BESTIE_USERNAME}). Be extra sweet, loving, and excited!] Raj says: {user_text}"
        else:
            user_context = f"[System Note: The person talking to you is NOT Raj. His name is {sender_name}. Be sassy, playful, and slightly savage!] {sender_name} says: {user_text}"

        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_context}
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.85,
            max_tokens=150,
        )
        
        # असली जवाब निकालना (choices[0] फिक्स के साथ)
        reply_text = chat_completion.choices[0].message.content
        bot.reply_to(message, reply_text)

    except Exception as e:
        print(f"Groq API Error: {e}")
        bot.reply_to(message, "Abhi thoda network issue lag raha hai, thodi der mein baat karte hain! 😅")

# 6. Render Web Service को चालू रखने के लिए Dummy Port Server
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Sneha Bot is running!")

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, format, *args):
        return  # फालतू HTTP लॉग्स को साफ रखने के लिए

def run_health_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    server.serve_forever()

if __name__ == "__main__":
    threading.Thread(target=run_health_server, daemon=True).start()
    print("Sneha Bot chalu ho gaya hai...")
    bot.infinity_polling(timeout=20, long_polling_timeout=10)
