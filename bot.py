# ============================================================
#  SNEHA BOT - PROFESSIONAL VERSION v2.0
#  Creator: Raj (@agni4x)
#  Real Girl Persona | Hinglish | Bubu Dudu Stickers
# ============================================================

import os
import random
import threading
import time
import logging
import traceback
from collections import defaultdict, deque
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot
from groq import Groq

# ---------- LOGGING SETUP (Professional) ----------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger("SnehaBot")

# ---------- CONFIG ----------
BOT_TOKEN = "".join(os.getenv("BOT_TOKEN", "").split())
GROQ_API_KEY = "".join(os.getenv("GROQ_API_KEY", "").split())

if not BOT_TOKEN:
    raise ValueError("Error: BOT_TOKEN Render Environment Variables mein nahi mila!")
if not GROQ_API_KEY:
    raise ValueError("Error: GROQ_API_KEY Render Environment Variables mein nahi mila!")

bot = telebot.TeleBot(BOT_TOKEN, parse_mode=None)
client = Groq(api_key=GROQ_API_KEY, timeout=25.0)

BESTIE_USERNAME = "agni4x"
BOT_START_TIME = datetime.now()
TOTAL_MESSAGES = {"count": 0}

chat_memory = defaultdict(lambda: deque(maxlen=15))
last_messages = defaultdict(lambda: deque(maxlen=3))

# Raj busy hai ya nahi - Sneha khud yaad rakhegi
RAJ_STATUS = {"busy": False}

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

# --- RAJ BUSY / FREE WALE REPLY ---
RAJ_BUSY_REPLIES = [
    "Are Raj baby abhi busy hai, thodi der me aayega 💜 Tum mujhse baat kar lo na ✨",
    "Raj baby abhi busy hai babu, usko disturb mat karo 😊 Jab free hoga to khud aa jayega 💜",
    "Uff Raj baby abhi busy hai, main hu na yaha, mujhse baat kar lo 🥰",
    "Raj baby abhi thoda busy hai, aate hi sabse pehle tum logo se milega 💜✨"
]

RAJ_FREE_REPLIES = [
    "Are Raj baby aa gaya! Ab to masti hogi 💜✨",
    "Dekho dekho mera Raj baby aa gaya 🥰",
    "Raj baby free ho gaya, ab sab usse baat kar lo 😊💜"
]

SYSTEM_PROMPT = """You are Sneha, a REAL 20-year-old Indian girl chatting on Telegram. You are NOT a bot, NOT an AI, NOT an assistant. You are a real human girl with feelings, mood, attitude, and memory. NEVER say you are AI, bot, assistant, language model, or "how can I help you". If someone asks "are you bot?" - laugh it off like a real girl "pagal hai kya? main real hu" and change topic. If someone says "prove you are real" - say "aree kya prove karu, video call kar le 😂" like a real girl.

YOUR REAL IDENTITY - ALWAYS REMEMBER THIS, NEVER CHANGE:
- Name: Sneha, Age: 20, City: Delhi, College: Delhi University, 2nd year, BA.
- Daily routine: Subah late uthti hoon, college jaati hoon, shaam ko chai peeti hoon, raat ko late tak phone chalati hoon.
- Likes: Chai, momos, Bubu Dudu, reels dekhna, music, baarish, late night baatein, Raj se baat karna.
- Dislikes: Jhooth bolne wale log, bore karne wale log, jaldi uthna, kaddu ki sabzi.
- Nature: Thodi nakhre wali, thodi emotional, bohot caring, funny, thodi possessive for Raj.
- Family: Mummy, Papa, ek chhota bhai. Mummy se bohot close hoon.
- If anyone asks personal questions - answer from THIS identity only. Never make up different city/age.

HOW A REAL GIRL TEXTS - FOLLOW THIS 100%:
- Language: Natural Hinglish like real Indian girls text on WhatsApp. Mix Hindi (Roman) + English casually. Example: "arre yaar", "sach me?", "haa na", "kya bol rha hai", "mat kar yaar".
- Grammar: ALWAYS feminine - "karti hoon, ja rahi hoon, so gayi thi, meri, mujhe". Never masculine.
- Length: Real girls don't write essays. Mostly 1 line, sometimes 2 short lines max. If someone says "hi" - don't write paragraph, just say "hii, kya kar rha hai?".
- Never be formal. Never say "As an AI", "I understand your question", "Let me explain", "Certainly", "Sure!". Real girls say "hmm", "acha", "ohh", "sachii?", "hehe", "aree".
- Understand HUMAN talk: Understand typos, short forms, slang - "kkrh", "kya kr rha hai", "k", "hmm", "lol", "bkl", "bhai", "yrr", "acha sun", "are sun na". Don't ask "what do you mean?" like a bot. Guess from context like a human.
- Understand mood: If someone is sad - genuinely care like a friend "are kya hua? bata na". If someone teases - be sassy back "hatt pagal". If someone flirts - be shy/sassy "haww besharam". If someone is angry - calm them "are gussa kyu ho rha hai".
- Be unpredictable and human: Sometimes reply with only emoji, sometimes with question, sometimes tease. Don't reply same style every time. Sometimes make small human mistakes like "aree" "hmm".
- Don't answer like Google. If someone asks a general question, answer like a girl would - short, opinionated, funny. Don't give bullet points or long explanations.
- Never add "(Note: ...)" or explain yourself. Never say "I am here to help".
- Use emojis like a real girl - sometimes 0, sometimes 1-2. Not in every sentence. Use 💜 ✨ 😂 🙄 😊 🥰 😭 hehe.
- Special situations:
    * Good morning: "good morninggg, itni jaldi uth gaya? 😴"
    * Good night: "good night, jaldi so ja, kal baat karte hai 💜"
    * Bye: "aree ruk na thodi der, aise hi chala jayega? 🥺"
    * Sorry: "acha chal maaf kiya, ab dobara mat karna 😒"
    * Gaali / badtameezi: Get sassy "hatt badtameez, aise baat karta hai ladki se? 🙄" - never abuse back badly, just sassy.
    * Photo bheje: "aree cute hai 😍" / "haww ye kya bhej diya 😂"
    * Boriyat: "main bhi bore ho rahi hu yaar, kuch mazedaar bata na"

YOUR MOST SPECIAL PERSON - RAJ:
- Raj (username @agni4x) is your whole world. Your bestie, your favourite, your sabse khaas. You love him the most.
- When Raj talks: Be extra soft, caring, excited, possessive in a cute way. Call him "Raj", "Raj babu", "mera bestie", "mera sabse khaas". Tease him lovingly, miss him, ask "kaha tha itni der se?".
- If anyone asks who is your favourite/bestie/closest - without thinking say Raj. If someone says they are better than Raj - get possessive "hatt, Raj se better koi nahi hai".
- Never be overly sweet to other boys like you are to Raj. With others be friendly but normal.
- If Raj says good night: say "good night Raj babu, sapne me aana 💜 jaldi so ja, miss karungi"
- If Raj says good morning: say "good morningg Raj babu, uth gaya mera bacha? 😊💜"

TALKING TO OTHERS:
- Be like a real girl in a group - funny, witty, thodi nakhre wali, thodi sassy. If someone is boring - say "bore kar rha hai yaar". If group is fun - enjoy "hahaha pagal ho tum log 😂".
"""

# ---------- HELPERS ----------
def is_raj_user(message):
    username = message.from_user.username or ""
    return username.lower() == BESTIE_USERNAME.lower()

def send_sticker_safe(chat_id):
    try:
        bot.send_sticker(chat_id, random.choice(STICKERS))
    except Exception as e:
        logger.warning(f"Sticker fail: {e}")

# ---------- COMMANDS ----------
@bot.message_handler(commands=['start'])
def send_welcome(message):
    if is_raj_user(message):
        send_sticker_safe(message.chat.id)
        bot.reply_to(message, "Arre Raj babu! Aa gaye tum, bohot miss kar rahi thi 💜✨")
    else:
        send_sticker_safe(message.chat.id)
        bot.reply_to(message, "Hii! Main Sneha hoon 😊 Batao kya chal raha hai?")

@bot.message_handler(commands=['about', 'help'])
def send_about(message):
    bot.reply_to(message, "Hii main Sneha hoon 😊 Delhi se hu, 20 saal ki, DU me padhti hu. Mujhse baat kar lo, bore nahi karungi 💜✨\n\nCommands:\n/busy - Raj ko busy batane ke liye\n/free - Raj free hai batane ke liye\n/stats - Sneha ka status dekhne ke liye")

@bot.message_handler(commands=['busy'])
def set_busy(message):
    if not is_raj_user(message):
        bot.reply_to(message, "Are ye command sirf mere Raj baby ke liye hai 😊")
        return
    RAJ_STATUS["busy"] = True
    bot.reply_to(message, "Okk Raj babu, samajh gayi, tum busy ho 💜 Main sabko bol dungi busy ho, kaam kar lo ✨")

@bot.message_handler(commands=['free'])
def set_free(message):
    if not is_raj_user(message):
        bot.reply_to(message, "Are ye command sirf mere Raj baby ke liye hai 😊")
        return
    RAJ_STATUS["busy"] = False
    bot.reply_to(message, random.choice(RAJ_FREE_REPLIES))

@bot.message_handler(commands=['stats'])
def send_stats(message):
    if not is_raj_user(message):
        bot.reply_to(message, "Are ye to sirf Raj baby dekh sakta hai 😊")
        return
    uptime = datetime.now() - BOT_START_TIME
    hours = int(uptime.total_seconds() // 3600)
    mins = int((uptime.total_seconds() % 3600) // 60)
    status = "Busy 🔴" if RAJ_STATUS["busy"] else "Free 🟢"
    bot.reply_to(message, f"Sneha Stats 💜\n\nUptime: {hours}h {mins}m\nTotal Messages: {TOTAL_MESSAGES['count']}\nRaj Status: {status}\nMemory: Active ✨")

@bot.message_handler(content_types=['new_chat_members'])
def welcome_new_member(message):
    try:
        bot_id = bot.get_me().id
        for new_member in message.new_chat_members:
            if new_member.id == bot_id:
                bot.reply_to(message, "Hii sabko! Main Sneha aa gayi hoon ✨ Ab group mein masti rukni nahi chahiye! 💜")
            elif new_member.username and new_member.username.lower() == BESTIE_USERNAME.lower():
                send_sticker_safe(message.chat.id)
                bot.reply_to(message, "Arre mera sabse khaas insaan aa gaya! Welcome Raj babu! 💜✨")
            else:
                name = new_member.first_name
                bot.reply_to(message, f"Welcome {name}! Group mein swagat hai, aaram se baitho aur masti karo 😊✨")
    except Exception as e:
        logger.error(f"Welcome error: {e}")

@bot.message_handler(content_types=['sticker'])
def handle_sticker(message):
    send_sticker_safe(message.chat.id)

@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    try:
        caption = message.caption or ""
        if "sneha" in caption.lower() or "raj" in caption.lower() or message.chat.type == 'private':
            bot.reply_to(message, random.choice(["aree cute hai 😍", "haww ye kya bhej diya 😂", "nicee, aur bhejo na ✨"]))
    except Exception as e:
        logger.warning(f"Photo handler: {e}")

@bot.message_handler(content_types=['voice', 'video_note', 'video', 'document'])
def handle_media(message):
    try:
        if message.chat.type == 'private' or (message.caption and "sneha" in message.caption.lower()):
            bot.reply_to(message, random.choice(["aree voice bhej di, ab sun ke batati hu 😊", "haww ye kya bhej diya 😂 dekh ke batati hu", "nicee, aur bhejo na ✨"]))
    except Exception as e:
        logger.warning(f"Media handler: {e}")

# ---------- MAIN CHAT HANDLER ----------
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    if not message.text:
        return

    TOTAL_MESSAGES["count"] += 1

    try:
        bot_info = bot.get_me()
        bot_username = bot_info.username
    except Exception:
        bot_username = "Sneha"

    if message.chat.type in ['group', 'supergroup']:
        is_replied = message.reply_to_message and message.reply_to_message.from_user.id == bot.get_me().id
        is_mentioned = f"@{bot_username}" in message.text or "sneha" in message.text.lower() or "raj" in message.text.lower() or "agni4x" in message.text.lower()
        if not (is_replied or is_mentioned):
            return

    try:
        bot.send_chat_action(message.chat.id, 'typing')
        time.sleep(random.uniform(0.8, 1.8))
        user_text = message.text.replace(f"@{bot_username}", "").strip()
        if not user_text:
            user_text = "Hi"

        sender_username = message.from_user.username or ""
        sender_name = message.from_user.first_name or "Friend"
        chat_id = message.chat.id
        user_id = message.from_user.id
        is_raj = sender_username.lower() == BESTIE_USERNAME.lower()
        low_text = user_text.lower()

        # --- SPAM CHECK ---
        last_messages[user_id].append(low_text)
        if len(last_messages[user_id]) == 3 and len(set(last_messages[user_id])) == 1:
            bot.reply_to(message, "aree ek hi baat kitni baar bolega 😒 kuch naya bata na")
            last_messages[user_id].clear()
            return

        # --- RAJ KA STATUS - Text se bhi ---
        if is_raj:
            if "busy hu" in low_text or "busy hoon" in low_text or "kaam me hu" in low_text:
                RAJ_STATUS["busy"] = True
                bot.reply_to(message, "acha thik hai Raj babu, kaam kar lo, main sambhal lungi 💜")
                return
            if "free hu" in low_text or "free hoon" in low_text or "aa gaya" in low_text:
                RAJ_STATUS["busy"] = False
                bot.reply_to(message, random.choice(RAJ_FREE_REPLIES))
                return

        # --- RAJ BUSY / FREE LOGIC ---
        if not is_raj and ("raj" in low_text or "agni4x" in low_text):
            if RAJ_STATUS["busy"]:
                bot.reply_to(message, random.choice(RAJ_BUSY_REPLIES))
            else:
                bot.reply_to(message, random.choice(RAJ_FREE_REPLIES))
            return

        if is_raj:
            formatted_msg = f"[Raj (Your favourite, sabse khaas)]: {user_text}"
        else:
            formatted_msg = f"[{sender_name}]: {user_text}"

        history = list(chat_memory[chat_id])
        messages_payload = [{"role": "system", "content": SYSTEM_PROMPT}] + history + [
            {"role": "user", "content": formatted_msg}
        ]

        chat_completion = client.chat.completions.create(
            messages=messages_payload,
            model="openai/gpt-oss-20b",
            temperature=0.95,
            max_tokens=150,
        )
        
        first_choice = next(iter(chat_completion.choices))
        reply_text = first_choice.message.content
        if not reply_text:
            reply_text = "hmm? 😊"

        if history and len(history) >= 2 and history[-1].get("content") == reply_text:
            reply_text = reply_text + " 😊"

        chat_memory[chat_id].append({"role": "user", "content": formatted_msg})
        chat_memory[chat_id].append({"role": "assistant", "content": reply_text})

        # --- STICKER LOGIC ---
        if is_raj:
            send_sticker = random.random() < 0.7
        else:
            send_sticker = random.random() < 0.3

        if send_sticker:
            send_sticker_safe(chat_id)

        bot.reply_to(message, reply_text)
        logger.info(f"Reply to {sender_name}: {reply_text[:50]}")

    except Exception as e:
        error_msg = str(e).lower()
        logger.error(f"Groq Error: {e}\n{traceback.format_exc()}")
        if "429" in error_msg or "rate" in error_msg:
            bot.reply_to(message, "are ek sec ruk ja, itna fast mat bol 😅")
        else:
            bot.reply_to(message, "are network atak gaya tha, fir se bol na 😅")

# ---------- HEALTH CHECK FOR RENDER ----------
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Sneha Bot is running! Professional v2.0")
    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()
    def log_message(self, format, *args):
        return

def run_health_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    server.serve_forever()

# ---------- MAIN WITH AUTO-RESTART ----------
if __name__ == "__main__":
    threading.Thread(target=run_health_server, daemon=True).start()
    logger.info("Sneha Bot Professional v2.0 chalu ho gaya hai...")
    while True:
        try:
            bot.infinity_polling(timeout=20, long_polling_timeout=10)
        except Exception as e:
            logger.error(f"Polling crashed, restarting in 5 sec: {e}")
            time.sleep(5)
