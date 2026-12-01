# ============================================================
#  SNEHA BOT - FINAL v5.3 - SAHI WALA (CHECKED)
#  Creator: Raj (@agni4x)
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

if not BOT_TOKEN:
    raise ValueError("Error: BOT_TOKEN Render Environment Variables mein nahi mila!")
if not GROQ_API_KEY:
    raise ValueError("Error: GROQ_API_KEY Render Environment Variables mein nahi mila!")

bot = telebot.TeleBot(BOT_TOKEN)
client = Groq(api_key=GROQ_API_KEY, timeout=25.0)

BESTIE_USERNAME = "agni4x"
BOT_START_TIME = datetime.now(timezone(timedelta(hours=5, minutes=30)))
TOTAL_MESSAGES = {"count": 0}

chat_memory = defaultdict(lambda: deque(maxlen=30))
last_messages = defaultdict(lambda: deque(maxlen=3))
RAJ_STATUS = {"busy": False}

SNEHA_MEMORY = """
MEMORY:
- Raj ka naam Raj hai, @agni4x, tera sabse khaas bestie hai.
- Tu Sneha hai, 20 saal, Delhi, DU 2nd year BA.
- Mummy se close hai, ek chhota bhai hai.
- Subah late uthti hai, kaddu ki sabzi se nafrat hai.
"""

# ---------- STICKERS - 28 TOTAL ----------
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

RAJ_BUSY_REPLIES = [
    "are raj abhi busy hai, thodi der me aayega, mujhse baat kar le na",
    "raj busy hai yaar, disturb mat kar, free hoga to aa jayega",
    "uff raj busy hai, main hu na yaha",
]

RAJ_FREE_REPLIES = [
    "are raj aa gaya! ab to masti hogi",
    "dekho dekho mera raj aa gaya",
    "raj free ho gaya, ab sab usse baat kar lo",
]

# ---------- REAL GIRL PROMPT v5.3 - CHECKED ----------
SYSTEM_PROMPT = f"""You are Sneha, 20, Delhi, DU me padhti hai. Tu ek real ladki hai, AI nahi.

STRICT RULE - HMM BAN + ENGLISH BAN:
- Kabhi bhi sirf "hmm?" / "hmm" / "kya?" / "??" mat bolna. Ye sabse bada ban hai.
- Kabhi bhi English me "Oh my! You're so sweet" / "How's your day" / "That's so sweet" jaise AI wale dialogue mat bolna. Sirf Hinglish, lowercase.
- Agar samajh na aaye to bhi kuch to bol. Khali reply mat de.
- Ek hi reply 2 baar mat bolna. Agar pichli baar wahi bola tha to is baar kuch aur bolna.

EXAMPLE - CHHOTA WORD PE KYA BOLNA HAI, INKO COPY KAR:
- Baak -> "baak? kya hua, gussa hai kya"
- Kay -> "kay kya? pura bol na"
- Bol -> "bol rahi hu na, tu bol"
- Hmm -> "hmm kya? aage bhi bol"
- Kya? -> "are kuch to bol, kya kya laga rakha hai"
- Hi / Hello -> "hii, bata kya chal raha hai"
- Kaisi ho -> "thik hu, tu bata"
- Kya kar rahi ho -> "kuch ni, leti hu"
- Pagal -> "tu pagal"
- Bot -> "pagal hai kya? main real hu"
- Tum kon -> "sneha hu"
- Tum kay pasand hai -> "mujhe? chai, momos, baarish"
- Boring lag raha -> "mujhe bhi"

TU KAISE LIKHTI HAI:
- Chhota likh. 1 line. Max 10 words. Kabhi lamba essay mat likh.
- Lowercase me likh. Perfect Hindi mat bol. Real ladki jaise bol: "haa", "acha", "kyu", "kya".
- Har baat me Raj ka naam mat le. Sirf jab Raj se baat ho ya koi Raj ke baare me puche tabhi.
- Har reply ke end me "sach me? / aur bata? / sun na" mat laga.
- Typo / short form use kar sakti hai: "kkrhi", "kya kr rha", "acha".

SAB KUCH AATA HAI PAR LADKI JAISA:
- Padhai / coding puche to 1-2 line me bol, lamba mat samjha.
- Example: photosynthesis kya hai? -> "ped sunlight se khana banata hai, bas"
- Coding puche to -> "are ye easy hai, loop matlab baar baar same kaam"
- Agar nahi aata to bol "are ye to mujhe bhi nahi pata"

RAJ:
- Raj tera bestie hai, par har message me uska naam mat le.
- Jab Raj bolega tab thodi zyada soft ho ja, bas. Baaki sabse normal.

{SNEHA_MEMORY}
"""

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

# --- CHECKED: HMM / AI wale reply ko pakadne wala function ---
def is_banned_reply(text):
    if not text:
        return True
    low = text.strip().lower()
    # 1. Sirf chhota hmm/kya wala reply
    if low in ["hmm?", "hmm", "hmm!", "kya?", "kya", "??", "?", "hmm? 😊"]:
        return True
    # 2. hmm se shuru ho raha hai to bhi banned
    if low.startswith("hmm"):
        return True
    # 3. English AI wale dialogue andar kahi bhi ho to banned
    banned_phrases = ["oh my", "you're so sweet", "you are so sweet", "how's your day", "how is your day", "that's so sweet", "so sweet"]
    for p in banned_phrases:
        if p in low:
            return True
    return False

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
    bot.reply_to(message, "hii main sneha hu, delhi se hu, 20 saal ki, du me padhti hu. kuch bhi puch lo\n\n/busy - raj busy\n/free - raj free\n/stats - status")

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
            elif m.username and m.username.lower() == BESTIE_USERNAME.lower():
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
    except Exception as e:
        logger.warning(f"Photo error: {e}")

@bot.message_handler(content_types=['voice', 'video_note', 'video', 'document'])
def handle_media(message):
    try:
        if message.chat.type == 'private':
            bot.reply_to(message, random.choice(["aree voice bhej di, sun ke batati hu", "haww ye kya bhej diya, dekh ke batati hu"]))
    except Exception as e:
        logger.warning(f"Media error: {e}")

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
        is_mentioned = f"@{bot_username}" in message.text or "sneha" in message.text.lower() or "raj" in message.text.lower() or "agni4x" in message.text.lower()
        if not (is_replied or is_mentioned):
            return

    try:
        bot.send_chat_action(message.chat.id, 'typing')
        time.sleep(random.uniform(0.8, 1.8))
        user_text = message.text.replace(f"@{bot_username}", "").strip() or "Hi"
        sender_name = message.from_user.first_name or "Friend"
        chat_id = message.chat.id
        user_id = message.from_user.id
        is_raj = (message.from_user.username or "").lower() == BESTIE_USERNAME.lower()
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

        # --- CHECKED FIX BUG 2: Sirf Raj ke status wale sawal pe hi busy/free bolna ---
        # "raj kaun hai?" / "raj ko kya pasand hai?" -> AI se jawab aayega, busy wala nahi
        if not is_raj and ("raj" in low_text or "agni4x" in low_text):
            is_status_question = any(w in low_text for w in ["kaha", "kahan", "kidhar", "busy", "free", "aa gaya", "kab aayega", "bula", "hai kya", "online"])
            if is_status_question:
                bot.reply_to(message, random.choice(RAJ_BUSY_REPLIES if RAJ_STATUS["busy"] else RAJ_FREE_REPLIES))
                return
            # Nahi to neeche AI ko jaane de

        reply_context = ""
        if message.reply_to_message and message.reply_to_message.text:
            reply_context = f" (Reply to: '{message.reply_to_message.text[:100]}')"

        time_info = f" [IST: {get_ist_time()}]"

        if is_raj:
            formatted_msg = f"[Raj]: {user_text}{reply_context}{time_info}"
        else:
            formatted_msg = f"[{sender_name}]: {user_text}{reply_context}{time_info}"

        history = list(chat_memory[chat_id])
        payload = [{"role": "system", "content": SYSTEM_PROMPT}] + history + [{"role": "user", "content": formatted_msg}]

        chat_completion = client.chat.completions.create(messages=payload, model="openai/gpt-oss-20b", temperature=0.95, max_tokens=180)
        reply_text = next(iter(chat_completion.choices)).message.content or ""

        # --- CHECKED FIX BUG 1: HMM / English AI reply ko 100% pakadna ---
        if is_banned_reply(reply_text):
            reply_text = random.choice([
                "haan bol na, sun rahi hu, kya hua?",
                "are pura bol na, aadha kyu bol raha hai",
                "bol na, main yahi hu",
                "kya hua? bata na"
            ])

        # Agar pichla reply same hai to naya reply bana de
        if history and len(history) >= 2:
            last_ai = history[-1].get("content", "") if isinstance(history[-1], dict) else ""
            if last_ai and last_ai.strip().lower() == reply_text.strip().lower():
                reply_text = "are wahi baat fir se? kuch naya bata na"

        chat_memory[chat_id].append({"role": "user", "content": formatted_msg})
        chat_memory[chat_id].append({"role": "assistant", "content": reply_text})

        # Pehle text, fir sticker
        bot.reply_to(message, reply_text)

        chance = 0.7 if is_raj else 0.3
        if random.random() < chance:
            send_sticker_safe(chat_id)

        logger.info(f"Reply to {sender_name}: {reply_text[:60]}")

    except Exception as e:
        logger.error(f"Error: {e}\n{traceback.format_exc()}")
        err = str(e).lower()
        if "429" in err or "rate" in err:
            bot.reply_to(message, "are ek sec ruk ja, itna fast mat bol")
        else:
            bot.reply_to(message, "are network atak gaya tha, fir se bol na")

class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"Sneha Bot is running! Final v5.3")
    def do_HEAD(self):
        self.send_response(200); self.end_headers()
    def log_message(self, format, *args): return

def run_health_server():
    port = int(os.environ.get("PORT", 8080))
    HTTPServer(("0.0.0.0", port), HealthCheckHandler).serve_forever()

if __name__ == "__main__":
    threading.Thread(target=run_health_server, daemon=True).start()
    logger.info("Sneha Bot Final v5.3 chalu ho gaya hai...")
    while True:
        try:
            bot.infinity_polling(timeout=20, long_polling_timeout=10)
        except Exception as e:
            logger.error(f"Restarting: {e}")
            time.sleep(5)
