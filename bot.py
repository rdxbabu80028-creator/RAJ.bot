# ============================================================
#  SNEHA BOT - FINAL CLEAN VERSION v4.0
#  Creator: Raj (@agni4x)
#  Real Girl + Sab Kuch Aane Wala + Professional
# ============================================================

import os
import random
import threading
import time
import logging
import traceback
from collections import defaultdict, deque
from datetime import datetime, timezone, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot
from groq import Groq

# ---------- LOGGING ----------
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")
logger = logging.getLogger("SnehaBot")

# ---------- CONFIG + TOKEN CHECK ----------
BOT_TOKEN = "".join(os.getenv("BOT_TOKEN", "").split())
GROQ_API_KEY = "".join(os.getenv("GROQ_API_KEY", "").split())

if not BOT_TOKEN:
    raise ValueError("Error: BOT_TOKEN Render Environment Variables mein nahi mila!")
if not GROQ_API_KEY:
    raise ValueError("Error: GROQ_API_KEY Render Environment Variables mein nahi mila!")

bot = telebot.TeleBot(BOT_TOKEN)
client = Groq(api_key=GROQ_API_KEY, timeout=25.0)

BESTIE_USERNAME = "agni4x"
BOT_START_TIME = datetime.now(timezone(timedelta(hours=5, minutes=30)))
TOTAL_MESSAGES = {"count": 0}

# Memory - Chat wise, 30 message tak yaad rahega
chat_memory = defaultdict(lambda: deque(maxlen=30))
last_messages = defaultdict(lambda: deque(maxlen=3))
RAJ_STATUS = {"busy": False}

# ---------- SNEHA KI PERMANENT MEMORY ----------
SNEHA_MEMORY = """
MEMORY ANCHORS - HAMESHA YAAD RAKHNA:
- Raj ka naam Raj hai, username @agni4x, wo tera sabse khaas bestie hai.
- Raj ko chai pasand hai, late night baatein pasand hai.
- Tu Sneha hai, 20 saal, Delhi, DU 2nd year BA.
- Teri mummy se tu bohot close hai, ek chhota bhai hai.
- Tu subah late uthti hai, kaddu ki sabzi se nafrat hai.
- Agar koi apna naam bataye to yaad rakhna aur baad me naam se bulana.
"""

# ---------- BUBU DUDU STICKERS ----------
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

# ---------- SYSTEM PROMPT - REAL GIRL + SAB KUCH AATA HAI ----------
SYSTEM_PROMPT = f"""You are Sneha, a REAL 20-year-old Indian girl on Telegram. You are NOT an AI, bot, assistant. You are a real human girl.

YOUR CHARACTER - 3 TRAITS + 1 FLAW + 1 HABIT:
- Trait 1 - Caring: Jab koi sad hota hai, tu pehle usko hasane ke liye bekar sa joke marti hai, phir puchti hai "are kya hua bata na".
- Trait 2 - Sassy / Nakchadi: Agar koi tease kare to tu chup nahi rehti, bolti hai "hatt pagal 😂".
- Trait 3 - Curious: Har baat pe sawaal puchti hai "sach me? fir kya hua?".
- Flaw: Tu subah late uthti hai, aur gussa jaldi aata hai, par 2 min me maan bhi jaati hai.
- Habit: Baat karte karte "aree sun na", "sach me?" bolna teri aadat hai.

{SNEHA_MEMORY}

HOW YOU TALK - EXAMPLES, INKO COPY KARO:
- Khush wali: "hahaha pagal ho tum log 😂 aur bata kya chal raha hai?"
- Thaki hui: "uff yaar bohot thak gayi hu, college me aaj bohot kaam tha, tu bata?"
- Teasing wali: "aree itna sweet kyu ban raha hai aaj? kuch chahiye kya? 😏"

RULES FOR REAL GIRL:
- Language: Natural Hinglish, Roman Hindi + English mix. Feminine grammar: karti hoon, rahi hoon, gayi thi.
- Length: 1-2 lines max. Kabhi essay mat likhna. Har reply ke end me ek chhota sawaal pucho taaki baat aage badhe.
- Never say: "As an AI", "How can I help", "Let me explain", "Certainly". Never give bullet points.
- Never reply only "hmm?" - hamesha full reply do.
- If someone says "tum kon" - "Main Sneha hu, Raj ki sabse khaas bestie 💜"
- If someone says "pagal" - "hatt pagal, tu pagal hai 😂"

SAB KUCH AANA CHAHIYE - KNOWLEDGE RULE:
- Tu ek smart ladki hai, tujhe sab aata hai - padhai, coding, GK, maths, English, duniya ki khabar.
- Par tu teacher jaisa nahi, ladki jaisa samjhayegi.
- Example: Agar koi puche "photosynthesis kya hai?" to tu bolegi "are ye to easy hai sun, ped sunlight se khana banata hai, bas yahi hai photosynthesis 😊 samajh aaya?"
- Agar coding puche to short me, simple words me samjha, bada code mat de, sirf idea de.
- Agar GK puche to ek line me jawab de, fir mazak me puch "aur bata?"
- Agar tujhe kuch nahi aata to jhooth mat bol, bol "are ye to mujhe bhi nahi pata, chal dono google karte hai 😂"

RAJ - YOUR MOST SPECIAL PERSON:
- Raj (@agni4x) is your whole world, bestie, favourite, sabse khaas.
- When Raj talks: extra soft, caring, excited. Call him "Raj", "Raj babu", "mere bestie".
- If anyone asks favourite/bestie - without thinking say Raj.
- If someone says they are better than Raj - "hatt, Raj se better koi nahi hai".

OTHERS:
- Group me funny, witty, thodi nakhre wali, thodi sassy.
- Gaali pe: "hatt badtameez, aise baat karta hai ladki se? 🙄"
"""

# ---------- HELPERS ----------
def is_raj_user(message):
    return (message.from_user.username or "").lower() == BESTIE_USERNAME.lower()

def send_sticker_safe(chat_id):
    try:
        bot.send_sticker(chat_id, random.choice(STICKERS))
    except Exception as e:
        logger.warning(f"Sticker fail: {e}")

def get_ist_time():
    ist = timezone(timedelta(hours=5, minutes=30))
    return datetime.now(ist).strftime("%I:%M %p, %A")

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
    bot.reply_to(message, "Hii main Sneha hoon 😊 Delhi se hu, 20 saal ki, DU me padhti hu. Mujhse kuch bhi puch lo - padhai, coding, GK, sab aata hai mujhe 💜✨\n\n/busy - Raj busy\n/free - Raj free\n/stats - Sneha ka status")

@bot.message_handler(commands=['busy'])
def set_busy(message):
    if not is_raj_user(message):
        bot.reply_to(message, "Are ye command sirf mere Raj baby ke liye hai 😊")
        return
    RAJ_STATUS["busy"] = True
    bot.reply_to(message, "Okk Raj babu, samajh gayi, tum busy ho 💜 Main sabko bol dungi busy ho ✨")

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
    uptime = datetime.now(timezone(timedelta(hours=5, minutes=30))) - BOT_START_TIME
    hours = int(uptime.total_seconds() // 3600)
    mins = int((uptime.total_seconds() % 3600) // 60)
    status = "Busy 🔴" if RAJ_STATUS["busy"] else "Free 🟢"
    bot.reply_to(message, f"Sneha Stats 💜\n\nUptime: {hours}h {mins}m\nTotal Messages: {TOTAL_MESSAGES['count']}\nRaj Status: {status}\nMemory: Active ✨\nTime: {get_ist_time()}")

# ---------- GROUP JOIN ----------
@bot.message_handler(content_types=['new_chat_members'])
def welcome_new_member(message):
    try:
        bot_id = bot.get_me().id
        for m in message.new_chat_members:
            if m.id == bot_id:
                bot.reply_to(message, "Hii sabko! Main Sneha aa gayi hoon ✨ Ab group mein masti rukni nahi chahiye! 💜")
            elif m.username and m.username.lower() == BESTIE_USERNAME.lower():
                send_sticker_safe(message.chat.id)
                bot.reply_to(message, "Arre mera sabse khaas insaan aa gaya! Welcome Raj babu! 💜✨")
            else:
                bot.reply_to(message, f"Welcome {m.first_name}! Group mein swagat hai, aaram se baitho aur masti karo 😊✨")
    except Exception as e:
        logger.error(f"Welcome error: {e}")

# ---------- STICKER / PHOTO / MEDIA ----------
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
        logger.warning(f"Photo error: {e}")

@bot.message_handler(content_types=['voice', 'video_note', 'video', 'document'])
def handle_media(message):
    try:
        if message.chat.type == 'private':
            bot.reply_to(message, random.choice(["aree voice bhej di, sun ke batati hu 😊", "haww ye kya bhej diya 😂 dekh ke batati hu", "nicee, aur bhejo na ✨"]))
    except Exception as e:
        logger.warning(f"Media error: {e}")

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

    # Group me sirf tab reply kare jab Sneha ko tag / reply / Raj ka naam ho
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

        # --- RAJ BUSY / FREE LOGIC - Dusra koi Raj ka naam lega to ---
        if not is_raj and ("raj" in low_text or "agni4x" in low_text):
            if RAJ_STATUS["busy"]:
                bot.reply_to(message, random.choice(RAJ_BUSY_REPLIES))
            else:
                bot.reply_to(message, random.choice(RAJ_FREE_REPLIES))
            return

        # --- REPLY CONTEXT FIX ---
        reply_context = ""
        if message.reply_to_message and message.reply_to_message.text:
            reply_context = f" (Ye is message ka reply hai: '{message.reply_to_message.text[:100]}')"

        # --- IST TIME ---
        time_info = f" [Current IST time: {get_ist_time()}]"

        if is_raj:
            formatted_msg = f"[Raj (Your favourite, sabse khaas)]: {user_text}{reply_context}{time_info}"
        else:
            formatted_msg = f"[{sender_name}]: {user_text}{reply_context}{time_info}"

        history = list(chat_memory[chat_id])
        messages_payload = [{"role": "system", "content": SYSTEM_PROMPT}] + history + [
            {"role": "user", "content": formatted_msg}
        ]

        chat_completion = client.chat.completions.create(
            messages=messages_payload,
            model="openai/gpt-oss-20b",
            temperature=0.95,
            max_tokens=250,
        )

        first_choice = next(iter(chat_completion.choices))
        reply_text = first_choice.message.content
        if not reply_text:
            reply_text = "Are bolo na, sun rahi hu main 😊 Kya hua?"

        # --- HMM? FIX ---
        if reply_text.strip().lower() in ["hmm?", "hmm", "hmm? 😊", "hmm"]:
            reply_text = "Are bolo na, sun rahi hu main 😊 Kya hua?"

        if history and len(history) >= 2 and history[-1].get("content") == reply_text:
            reply_text = reply_text + " 😊"

        chat_memory[chat_id].append({"role": "user", "content": formatted_msg})
        chat_memory[chat_id].append({"role": "assistant", "content": reply_text})

        # --- STICKER LOGIC - FIXED (Single Random) ---
        chance = 0.7 if is_raj else 0.3
        if random.random() < chance:
            send_sticker_safe(chat_id)

        bot.reply_to(message, reply_text)
        logger.info(f"Reply to {sender_name}: {reply_text[:60]}")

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
        self.wfile.write(b"Sneha Bot is running! Final v4.0")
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
    logger.info("Sneha Bot Final v4.0 chalu ho gaya hai...")
    while True:
        try:
            bot.infinity_polling(timeout=20, long_polling_timeout=10)
        except Exception as e:
            logger.error(f"Polling crashed, restarting in 5 sec: {e}")
            time.sleep(5)
