import os
import re
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot
from telebot import types

# ========================================================
# --- Render 24/7 সচল রাখার জন্য সার্ভার ---
# ========================================================
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive and running 24/7!")

def run_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    server.serve_forever()

threading.Thread(target=run_health_server, daemon=True).start()

# ========================================================
# ----------------- আপনার তথ্যগুলো -----------------
# ========================================================
BOT_TOKEN = "8665209596:AAHQV2d5TqzQV3pRr3i7-BOYKprSmfZeI2E"
ADMIN_ID = 8608936185
WEB_APP_URL = "https://mdohidali3322-cell.github.io/topcoin-store/"  # আপনার ওয়েব অ্যাপের লিংক
CHANNEL_LINK = "https://t.me/Moin_Raj13"  # আপনার মেইন চ্যানেল
PROOF_CHANNEL_LINK = "https://t.me/PAYMENT_PROOF_R"  # পেমেন্ট প্রুফ চ্যানেল
SUPPORT_LINK = "https://t.me/Moin1239"  # সাপোর্ট আইডি

bot = telebot.TeleBot(BOT_TOKEN)

# ========================================================
# --- /start কমান্ড (শুধু চ্যানেল জয়েন ও ওয়েব অ্যাপ দেখাবে) ---
# ========================================================
@bot.message_handler(commands=['start'])
def start_cmd(message):
    chat_id = message.chat.id
    first_name = message.from_user.first_name

    # ১. স্ক্রিনে জমে থাকা পুরনো বড় বাটনগুলো চিরতরে মুছে ফেলা
    try:
        clean_msg = bot.send_message(chat_id, "🔄", reply_markup=types.ReplyKeyboardRemove())
        bot.delete_message(chat_id, clean_msg.message_id)
    except Exception:
        pass

    # ২. সুন্দর ইনলাইন বাটন তৈরি
    markup = types.InlineKeyboardMarkup(row_width=1)
    btn_webapp = types.InlineKeyboardButton("🚀 Open Web App / Sell Now", web_app=types.WebAppInfo(url=WEB_APP_URL))
    btn_proof = types.InlineKeyboardButton("📢 Join Payment Proof Channel", url=PROOF_CHANNEL_LINK)
    btn_channel = types.InlineKeyboardButton("🔥 Official Channel", url=CHANNEL_LINK)
    btn_support = types.InlineKeyboardButton("💬 Contact Support", url=SUPPORT_LINK)

    markup.add(btn_webapp, btn_proof, btn_channel, btn_support)

    welcome_text = (
        f"👋 **স্বাগতম, {first_name}!**\n\n"
        "🪙 **Top Coin & Binance Dollar Exchange Hub**\n\n"
        "⚠️ **জরুরি নোটিশ:** লেনদেন শুরু করার আগে অবশ্যই আমাদের অফিশিয়াল **Payment Proof** চ্যানেলে জয়েন করে নিন।\n\n"
        "👇 ডলার ও কয়েন সেল করতে নিচের **'Open Web App'** বাটনে চাপ দিন:"
    )

    bot.send_message(chat_id, welcome_text, parse_mode="Markdown", reply_markup=markup)

# ========================================================
# --- অ্যাডমিন রিপ্লাই সিস্টেম (পেমেন্ট প্রুফ কাস্টমারকে পাঠানো) ---
# ========================================================
@bot.message_handler(func=lambda msg: msg.chat.id == ADMIN_ID and msg.reply_to_message is not None, content_types=['photo', 'text'])
def admin_reply_to_customer(message):
    try:
        reply_msg = message.reply_to_message
        target_text = reply_msg.caption if reply_msg.caption else reply_msg.text
        if not target_text:
            return

        match = re.search(r'ID[:\s]*`?(\d+)`?', target_text)
        if match:
            customer_id = int(match.group(1))

            if message.content_type == 'photo':
                caption = (
                    "✅ আপনার পেমেন্ট সফলভাবে পাঠানো হয়েছে!\n"
                    "উপরে পেমেন্টের স্ক্রিনশট দেওয়া হলো। আমাদের সার্ভিস ব্যবহার করার জন্য ধন্যবাদ! 💖"
                )
                bot.send_photo(customer_id, message.photo[-1].file_id, caption=caption)
            else:
                bot.send_message(customer_id, f"📩 অ্যাডমিনের মেসেজ:\n\n{message.text}")

            bot.reply_to(message, "✅ কাস্টমারের ইনবক্সে পেমেন্ট প্রুফ সফলভাবে পৌঁছে গেছে!")
        else:
            bot.reply_to(message, "⚠️ কাস্টমারের Telegram ID পাওয়া যায়নি।")
    except Exception as e:
        bot.reply_to(message, f"❌ পাঠানো যায়নি: {str(e)}")

# বট ২৪ ঘণ্টা চালু রাখা
bot.infinity_polling()
