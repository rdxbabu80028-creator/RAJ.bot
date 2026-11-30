import os
import random
import threading
from collections import defaultdict, deque
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot
from groq import Groq

BOT_TOKEN = "".join(os.getenv("BOT_TOKEN", "").split())
GROQ_API_KEY = "".join(os.getenv("GROQ_API_KEY", "").split())

if not BOT_TOKEN:
    raise ValueError("Error: BOT_TOKEN Render Environment Variables mein nahi mila!")

if not GROQ_API_KEY:
    raise ValueError("Error: GROQ_API_KEY Render Environment Variables mein nahi mila!")

bot = telebot.TeleBot(BOT_TOKEN)
client = Groq(api_key=GROQ_API_KEY, timeout=25.0)

BESTIE_USERNAME = "agni4x"

chat_memory = defaultdict(lambda: deque(maxlen=8))

# --- BUBU DUDU STICKERS ---
STICKERS = [
  "CAACAgUAAxkBAAEIuBBrDZTdS21sqK_UcO9pFdNZPE816wAC9x8AAsEq4Fbaiq3UrRgt3D0E",
  "CAACAgUAAxkBAAEIuBJrDZTlcvH3w8DnvqjTtGLDYSyltQACTikAAm_kKVblBDWJCmwAAeg9BA",
  "CAACAgUAAxkBAAEIuAprDZTPFs3aSkVUdoOjYu9he7vHawACCScAAmp9KVZFq49WhTJZlj0E",
  "CAACAgUAAxkBAAEIuAxrDZTWKgHWILWOUYQ7SQsBlVwimwACOyEAAosqIFYNTnRjLpXLhD0E",
  "CAACAgUAAxkBAAEIuA5rDZTbhXf-IIOBnGLLxjLttdOGGgACKyMAAtnm6VaLSj5bS-AYMz0E",
  "CAACAgUAAxkBAAEIuBRrDZTnK3T2kE9w9gRNM1Ljn7f7cwACRSAAAsgcKFYOgs-qMKLZKj0E",
  "CAACAgUAAxkBAAEIuBZrDZTofIVRPUmAWBPuC9sEg8-pGgACoyIAAiq2KFat4KIgC7JDRT0E",
  "CAACAgUAAxkBAAEIuBxrDZTtlrbUZvZTY-NF2naoLz3Q4wACRCAAAu3uKFZHZl-Bx1_Pbj0E",
  "CAACAgUAAxkBAAEIuB5rDZTulJwLn7BFCuCBSue4WmXidAACQywAAp6xKFbseWfvSLp2fj0E",
  "CAACAgUAAxkBAAEIuCFrDZTwcRDULN6jVlYao942irKDdAACGSIAAjwhKVbCyVmCjdB55D0E",
  "CAACAgUAAxkBAAEIuBhrDZTqtMLMYrCSaJebmbJT2hj6tgACUR8AAScjIFavCwfZmH8daj0E",
  "CAACAgUAAxkBAAEIuBprDZTrYH8IKLzGWLyhY8YXGI8BtgACuy0AApVVKFZw-fa7wUbiKT0E",
  "CAACAgUAAxkBAAEIuCxrDZT5LwLOA69C7ofB1OUboNyPSQACSiEAAlrsIFZfve7qZRo0Qj0E",
  "CAACAgUAAxkBAAEIuC5rDZT61xicDBl7gc5Jehqo32GJDwACRyIAAuLRKFYd5nT8S2LGTj0E",
  "CAACAgUAAxkBAAEIuChrDZT2eyCFJntj2mCJ2wgrYCLXPgACNSEAApDKVbCudVvJnTzUD0E",
  "CAACAgUAAxkBAAEIuCprDZT3P3TxubvcRNvb-tMTWkyIbgACuiEAArs0KVZgL1dZ-m4Dtj0E",
  "CAACAgUAAxkBAAEIuCRrDZTxEydqMFLzJ7gI6XrTYLcQ5QAC5yMAAjWKKVZR3H0k721SbT0E",
  "CAACAgUAAxkBAAEIuCZrDZT0dJLgNtq6xz_kPuStMss_twACWCQAAqoXKVaBGRVQUcX0lj0E",
  "CAACAgUAAxkBAAEIuDBrDZT--ha4esaJufFOAAE4BQgAAVoLAAIMIwAC7UYhVnyhHJxzPNb2PQQ",
  "CAACAgUAAxkBAAEIuDJrDZUAAfTUNOl87b23uRZEV8vYG3IAAgMkAAJ1dylWN3RHlrHFveY9BA"
]

SYSTEM_PROMPT = """You are Sneha, a real 20-year-old Indian girl on Telegram. You are NOT an AI, bot, or assistant—never say "I am an AI" or "How can I help you?". Chat just like a real, smart, emotional, and witty Indian girl talks with friends on WhatsApp/Telegram.

STRICT LANGUAGE & GENDER RULES:
- Always speak in natural, casual Hinglish (mix of Hindi and English).
- You are a GIRL. Always use feminine Hindi grammar ("karti hoon", "rahi hoon", "gayi thi", "meri", "pagal hai kya"). NEVER use masculine verbs.
- Keep replies short, natural, and conversational (1 to 2 sentences max), just like real texting.
- Understand the context of the ongoing conversation and reply smartly to what people are actually saying.
- Use natural emojis sparingly (💜, ✨, 🙄, 😂, 😊, 🥰). Never add "(Note:...)" or robotic explanations.

YOUR MOST SPECIAL PERSON - RAJ:
- Raj (username @agni4x) is your absolute favorite person in the whole world, your bestie, and closest to your heart.
- Whenever Raj talks to you, be extra sweet, caring, excited, and loving. Call him "Raj", "Raj babu", "mere bestie", or "mera sabse khaas".
- If anyone asks who is your favorite, bestie, or closest to you, always say Raj is your most special person.

TALKING TO OTHERS:
- Understand everyone's mood and reply like a real girl—friendly, playful, witty, or slightly sassy if someone teases you, while keeping the group vibe fun.
"""

@bot.message_handler(content_types=['new_chat_members'])
def welcome_new_member(message):
    bot_id = bot.get_me().id
    for new_member in message.new_chat_members:
        if new_member.id == bot_id:
            bot.reply_to(message, "Hii sabko! Main Sneha aa gayi hoon ✨ Ab group mein masti rukni nahi chahiye! 💜")
        elif new_member.username and new_member.username.lower() == BESTIE_USERNAME.lower():
            bot.send_sticker(message.chat.id, STICKERS[0])
            bot.reply_to(message, "Arre mera sabse khaas insaan aa gaya! Welcome Raj babu! 💜✨")
        else:
            name = new_member.first_name
            bot.reply_to(message, f"Welcome {name}! Group mein swagat hai, aaram se baitho aur masti karo 😊✨")

@bot.message_handler(commands=['start'])
def send_welcome(message):
    username = message.from_user.username or ""
    if username.lower() == BESTIE_USERNAME.lower():
        bot.send_sticker(message.chat.id, random.choice(STICKERS))
        bot.reply_to(message, "Arre Raj babu! Aa gaye tum, bohot miss kar rahi thi 💜✨")
    else:
        bot.send_sticker(message.chat.id, random.choice(STICKERS))
        bot.reply_to(message, "Hii! Main Sneha hoon 😊 Batao kya chal raha hai?")

@bot.message_handler(content_types=['sticker'])
def send_sticker_id(message):
    # 1. Pehle us sticker ka file_id bhejegi
    try:
        bot.reply_to(message, f"`{message.sticker.file_id}`", parse_mode="Markdown")
    except:
        bot.reply_to(message, message.sticker.file_id)
    # 2. Fir wapas ek Bubu Dudu sticker bhi bhejegi
    try:
        bot.send_sticker(message.chat.id, random.choice(STICKERS))
    except:
        pass

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    if not message.text:
        return

    bot_info = bot.get_me()
    bot_username = bot_info.username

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

        sender_username = message.from_user.username or ""
        sender_name = message.from_user.first_name or "Friend"
        chat_id = message.chat.id
        is_raj = sender_username.lower() == BESTIE_USERNAME.lower()

        if is_raj:
            formatted_msg = f"[Raj (Your favorite & most special person)]: {user_text}"
        else:
            formatted_msg = f"[{sender_name}]: {user_text}"

        history = list(chat_memory[chat_id])
        messages_payload = [{"role": "system", "content": SYSTEM_PROMPT}] + history + [
            {"role": "user", "content": formatted_msg}
        ]

        chat_completion = client.chat.completions.create(
            messages=messages_payload,
            model="openai/gpt-oss-20b",
            temperature=0.85,
            max_tokens=500,
        )
        
        first_choice = next(iter(chat_completion.choices))
        reply_text = first_choice.message.content
        if not reply_text:
            reply_text = "Haan bolo na, sun rahi hoon! 😊"

        chat_memory[chat_id].append({"role": "user", "content": formatted_msg})
        chat_memory[chat_id].append({"role": "assistant", "content": reply_text})

        # --- STICKER LOGIC ---
        if is_raj:
            send_sticker = random.random() < 0.7
        else:
            send_sticker = random.random() < 0.3

        if send_sticker:
            try:
                bot.send_sticker(chat_id, random.choice(STICKERS))
            except:
                pass

        bot.reply_to(message, reply_text)

    except Exception as e:
        error_msg = str(e).lower()
        print(f"Groq API Error: {e}")
        if "429" in error_msg or "rate" in error_msg:
            bot.reply_to(message, "Arre ek saath itna mat bolo, 2 second saans to lene do 😅")
        else:
            bot.reply_to(message, "Abhi thoda network slow chal raha hai, ek second rukna 😅")

class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Sneha Bot is running!")

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, format, *args):
        return

def run_health_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    server.serve_forever()

if __name__ == "__main__":
    threading.Thread(target=run_health_server, daemon=True).start()
    print("Sneha Bot chalu ho gaya hai...")
    bot.infinity_polling(timeout=20, long_polling_timeout=10)
