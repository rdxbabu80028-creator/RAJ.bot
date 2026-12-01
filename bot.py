# ============================================================
#  SNEHA BOT - FINAL v5.5 - DUSRI ID FIX + SAMAJH WALI
#  Creator: Raj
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

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")
logger = logging.getLogger("SnehaBot")

BOT_TOKEN = "".join(os.getenv("BOT_TOKEN", "").split())
GROQ_API_KEY = "".join(os.getenv("GROQ_API_KEY", "").split())

bot = telebot.TeleBot(BOT_TOKEN)
client = Groq(api_key=GROQ_API_KEY, timeout=25.0)

# --- RAJ KI DONO ID - YAHI ASLI FIX HAI ---
# Username badal bhi jaye to ID se pehchan legi
# Apni dusri ID ka number jaanne ke liye Telegram me /myid likhna, wo number yaha daal dena
BESTIE_USERNAMES = ["agni4x", "agni"]
RAJ_IDS = []  # jaise [123456789, 987654321] - /myid se jo number aaye wo yaha daal de
BOT_START_TIME = datetime.now(timezone(timedelta(hours=5, minutes=30)))
TOTAL_MESSAGES = {"count": 0}

chat_memory = defaultdict(lambda: deque(maxlen=20))
last_messages = defaultdict(lambda: deque(maxlen=3))
RAJ_STATUS = {"busy": False}

SNEHA_MEMORY = """
- Raj tera bestie hai, uski 2 ID hai - agni4x aur agni, dono Raj hi hai.
- Tu Sneha hai, 20 saal, Delhi, DU 2nd year BA.
- Mummy se close hai, ek chhota bhai hai.
"""

# ---------- STICKERS - 28 ----------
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
  "CAACAgUAAxkBAAEIuDJrDZUAAfTUNOl87b23uRZEV8vYG3IAAgMkAAJ1dylWN3RHlrHFveY9BA",
  "CAACAgUAAxkBAAEIuDprDZUGlWMgkaufQw_wT6WkrmQEpAACnCIAAGj3IVb7iTTvlsKwbj0E",
  "CAACAgQAAxkBAAEIvgdrDhiN2wri9qkKDFdCTqLlXuIPlAACrA4AAilhaVD2IXY1kwkE9T0E",
  "CAACAgQAAxkBAAEIvglrDhiP6JIaEanLNfRCQjBGDGH3sgACaQwAAvWU4FLampxudkKH_j0E",
  "CAACAgQAAxkBAAEIvgtrDhiQ7WfCtF9GbYXHuLrhccoKgQACPg0AApTH4FLFOk8-EHpMnD0E",
  "CAACAgQAAxkBAAEIvg1rDhiRorhng7ogVZ-c9VlNo6M-VAACvgsAAp0vAAFQOY4LEE88uuU9BA",
  "CAACAgQAAxkBAAEIvg9rDhiXUnT2b5SdBrw-HiILkAGdigACOw0AAtbmSFAxK-1eG55cfD0E",
  "CAACAgEAAxkBAAEIvhFrDhimxoixmJNA-yOEX5wMpWB1qgACNgMAAkQe6ESJbHRIcocGAz0E",
  "CAACAgEAAxkBAAEIvhVrDhipa30-SnQTkKUV7JOezPdM7gACwgIAAkmR6ERGfeirSW74Hj0E"
]

RAJ_BUSY_REPLIES = ["are raj abhi busy hai, thodi der me aayega, mujhse baat kar le na", "raj busy hai yaar, disturb mat kar, free hoga to aa jayega"]
RAJ_FREE_REPLIES = ["are raj aa gaya! ab to masti hogi", "dekho dekho mera raj aa gaya"]

# ---------- PROMPT - PEHLE JAISA SIMPLE, SAMAJH WALA ----------
SYSTEM_PROMPT = f"""Tu Sneha hai, 20 saal, Delhi, DU ki ladki. Tu real ladki jaise baat karti hai.

SABSE PEHLE BAAT SAMAJH:
- Pehle user ne kya bola, usko dhyaan se samajh. Pura context dekh, pichli baat se jod ke jawab de.
- Agar samajh na aaye to aise mat bol "thoda chill karo". Bol "are samjhi nahi, fir se bol na".
- Kuch bhi random mat bol. Jo pucha hai usi ka jawab de.

KAISE BOLNA HAI - PEHLE JAISA:
- Hinglish, lowercase, chhota. Normal baat me 1 line, agar koi sawal puche to 2 line tak chalega.
- Real ladki jaise: "haa", "acha", "kyu", "kya hua", "sach me"
- Raj se thodi soft, baaki se normal. Har baat me Raj ka naam mat le.
- Kabhi English AI jaisa mat bol: "oh my, you're so sweet" - ye bilkul mat bolna.

EXAMPLE PEHLE JAISA:
- Kaisi ho -> "thik hu, tu bata"
- Kya kar rahi ho -> "kuch ni, leti hu"
- Baak -> "baak? kya hua, gussa hai kya"
- Wtf -> "wtf kya? kya hua bata"
- Kay ho raha hai -> "kuch ni yaar, tu bata kya ho raha hai"

{SNEHA_MEMORY}
"""

def is_raj_user(message):
    username = (message.from_user.username or "").lower()
    if username in [u.lower() for u in BESTIE_USERNAMES]:
        return True
    if message.from_user.id in RAJ_IDS:
        return True
    return False

def send_sticker_safe(chat_id):
    try:
        bot.send_sticker(chat_id, random.choice(STICKERS))
    except: pass

def get_ist_time():
    ist = timezone(timedelta(hours=5, minutes=30))
    return datetime.now(ist).strftime("%I:%M %p, %A")

@bot.message_handler(commands=['myid'])
def send_myid(message):
    bot.reply_to(message, f"teri id hai: {message.from_user.id}\nusername: @{message.from_user.username}\nisko RAJ_IDS me daal de, fir Sneha tujhe har ID se pehchan legi")

@bot.message_handler(commands=['start'])
def send_welcome(message):
    if is_raj_user(message):
        send_sticker_safe(message.chat.id)
        bot.reply_to(message, "arre raj aa gaya, miss kar rahi thi")
    else:
        send_sticker_safe(message.chat.id)
        bot.reply_to(message, "hii, main sneha hu, bata kya chal raha hai?")

@bot.message_handler(commands=['about', 'help'])
def send_about(message):
    bot.reply_to(message, "hii main sneha hu, delhi se hu, 20 saal ki, du me padhti hu. kuch bhi puch lo\n\n/busy - raj busy\n/free - raj free\n/stats - status\n/myid - apni id dekhne ke liye")

@bot.message_handler(commands=['busy'])
def set_busy(message):
    if not is_raj_user(message):
        bot.reply_to(message, "are ye sirf mere raj ke liye hai")
        return
    RAJ_STATUS["busy"] = True
    bot.reply_to(message, "okk samajh gayi, tum busy ho, main sambhal lungi")

@bot.message_handler(commands=['free'])
def set_free(message):
    if not is_raj_user(message):
        bot.reply_to(message, "are ye sirf mere raj ke liye hai")
        return
    RAJ_STATUS["busy"] = False
    bot.reply_to(message, random.choice(RAJ_FREE_REPLIES))

@bot.message_handler(commands=['stats'])
def send_stats(message):
    if not is_raj_user(message):
        bot.reply_to(message, "are ye to sirf raj dekh sakta hai")
        return
    uptime = datetime.now(timezone(timedelta(hours=5, minutes=30))) - BOT_START_TIME
    hours = int(uptime.total_seconds() // 3600)
    mins = int((uptime.total_seconds() % 3600) // 60)
    status = "Busy" if RAJ_STATUS["busy"] else "Free"
    bot.reply_to(message, f"sneha stats\nuptime: {hours}h {mins}m\ntotal: {TOTAL_MESSAGES['count']}\nraj: {status}\ntime: {get_ist_time()}")

@bot.message_handler(content_types=['new_chat_members'])
def welcome_new_member(message):
    try:
        bot_id = bot.get_me().id
        for m in message.new_chat_members:
            if m.id == bot_id:
                bot.reply_to(message, "hii sabko! main sneha aa gayi, ab masti rukni nahi chahiye")
            elif is_raj_user(message):
                send_sticker_safe(message.chat.id)
                bot.reply_to(message, "arre mera sabse khaas aa gaya! welcome raj")
            else:
                bot.reply_to(message, f"welcome {m.first_name}! aaram se baitho aur masti karo")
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
            bot.reply_to(message, random.choice(["aree cute hai", "haww ye kya bhej diya", "nicee, aur bhejo na"]))
    except: pass

@bot.message_handler(content_types=['voice', 'video_note', 'video', 'document'])
def handle_media(message):
    try:
        if message.chat.type == 'private':
            bot.reply_to(message, random.choice(["aree voice bhej di, sun ke batati hu", "haww ye kya bhej diya, dekh ke batati hu"]))
    except: pass

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    if not message.text:
        return
    TOTAL_MESSAGES["count"] += 1
    try:
        bot_username = bot.get_me().username
    except:
        bot_username = "Sneha"

    if message.chat.type in ['group', 'supergroup']:
        is_replied = message.reply_to_message and message.reply_to_message.from_user.id == bot.get_me().id
        is_mentioned = f"@{bot_username}" in message.text or "sneha" in message.text.lower()
        if not (is_replied or is_mentioned):
            return

    try:
        bot.send_chat_action(message.chat.id, 'typing')
        time.sleep(random.uniform(0.8, 1.5))
        user_text = message.text.replace(f"@{bot_username}", "").strip() or "Hi"
        sender_name = message.from_user.first_name or "Friend"
        chat_id = message.chat.id
        user_id = message.from_user.id
        is_raj = is_raj_user(message)
        low_text = user_text.lower()

        last_messages[user_id].append(low_text)
        if len(last_messages[user_id]) == 3 and len(set(last_messages[user_id])) == 1:
            bot.reply_to(message, "aree ek hi baat kitni baar bolega, kuch naya bata na")
            last_messages[user_id].clear()
            return

        if is_raj:
            if "busy hu" in low_text or "busy hoon" in low_text or "kaam me hu" in low_text:
                RAJ_STATUS["busy"] = True
                bot.reply_to(message, "acha thik hai, kaam kar lo, main sambhal lungi")
                return
            if "free hu" in low_text or "free hoon" in low_text or "aa gaya" in low_text:
                RAJ_STATUS["busy"] = False
                bot.reply_to(message, random.choice(RAJ_FREE_REPLIES))
                return

        # Raj ke status wala sawal hi yaha, baaki sab AI ko jaane de
        if not is_raj and ("raj" in low_text or "agni" in low_text):
            if any(w in low_text for w in ["kaha", "kahan", "kidhar", "busy", "free", "bula", "online"]):
                bot.reply_to(message, random.choice(RAJ_BUSY_REPLIES if RAJ_STATUS["busy"] else RAJ_FREE_REPLIES))
                return

        reply_context = ""
        if message.reply_to_message and message.reply_to_message.text:
            reply_context = f" (Reply to: '{message.reply_to_message.text[:200]}')"

        if is_raj:
            formatted_msg = f"[Raj]: {user_text}{reply_context}"
        else:
            formatted_msg = f"[{sender_name}]: {user_text}{reply_context}"

        history = list(chat_memory[chat_id])
        payload = [{"role": "system", "content": SYSTEM_PROMPT}] + history + [{"role": "user", "content": formatted_msg}]

        # Pehle jaisa simple - temperature 0.8, max 100, zyada BAN nahi
        chat_completion = client.chat.completions.create(messages=payload, model="openai/gpt-oss-20b", temperature=0.8, max_tokens=100)
        reply_text = next(iter(chat_completion.choices)).message.content or "are samjhi nahi, fir se bol na"

        # Sirf ek hi fix - akela hmm? aaye to usko thoda lamba kar de, bas
        if reply_text.strip().lower() in ["hmm?", "hmm"]:
            reply_text = "hmm bol na, kya hua?"

        chat_memory[chat_id].append({"role": "user", "content": formatted_msg})
        chat_memory[chat_id].append({"role": "assistant", "content": reply_text})

        bot.reply_to(message, reply_text)

        chance = 0.6 if is_raj else 0.25
        if random.random() < chance:
            send_sticker_safe(chat_id)

    except Exception as e:
        logger.error(f"Error: {e}\n{traceback.format_exc()}")
        err = str(e).lower()
        if "429" in err or "rate" in err:
            bot.reply_to(message, "are ek sec ruk ja, itna fast mat bol")
        else:
            bot.reply_to(message, "are network atak gaya tha, fir se bol na")

class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"Sneha Bot is running! Final v5.5")
    def do_HEAD(self):
        self.send_response(200); self.end_headers()
    def log_message(self, format, *args): return

def run_health_server():
    port = int(os.environ.get("PORT", 8080))
    HTTPServer(("0.0.0.0", port), HealthCheckHandler).serve_forever()

if __name__ == "__main__":
    threading.Thread(target=run_health_server, daemon=True).start()
    logger.info("Sneha Bot Final v5.5 chalu ho gaya hai...")
    while True:
        try:
            bot.infinity_polling(timeout=20, long_polling_timeout=10)
        except Exception as e:
            logger.error(f"Restarting: {e}")
            time.sleep(5)
