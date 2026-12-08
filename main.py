import os
import re
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot
from telebot import types

# Render 24/7 লাইভ রাখার সার্ভার
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"MOINRAJEXBOT is running 24/7!")

def run_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    server.serve_forever()

threading.Thread(target=run_health_server, daemon=True).start()

# ========================================================
# ----------------- আপনার নতুন বটের তথ্য ------------------
# ========================================================
BOT_TOKEN = "8657267350:AAENH7feCa9rUQaSJtyCT9Xp8oluzLSdX7I"
ADMIN_ID = 8608936185
BOT_USERNAME = "MOINRAJEXBOT"
WEB_APP_URL = "https://mdohidali3322-cell.github.io/topcoin-store/"

PROOF_CHANNEL_USER = "@PAYMENT_PROOF_R"
PROOF_CHANNEL_LINK = "https://t.me/PAYMENT_PROOF_R"

MAIN_CHANNEL_USER = "@Moin_Raj13"
MAIN_CHANNEL_LINK = "https://t.me/Moin_Raj13"
# ========================================================

bot = telebot.TeleBot(BOT_TOKEN)
user_data = {}

# কাস্টমার উভয় চ্যানেলে জয়েন আছে কি না তা যাচাই করার ফাংশন
def check_both_channels(user_id):
    ch1_joined = False
    try:
        m1 = bot.get_chat_member(PROOF_CHANNEL_USER, user_id)
        if m1.status in ['member', 'administrator', 'creator']:
            ch1_joined = True
    except Exception:
        ch1_joined = True

    ch2_joined = False
    try:
        m2 = bot.get_chat_member(MAIN_CHANNEL_USER, user_id)
        if m2.status in ['member', 'administrator', 'creator']:
            ch2_joined = True
    except Exception:
        ch2_joined = True

    return ch1_joined and ch2_joined

# /start হ্যান্ডলার
@bot.message_handler(commands=['start'])
def start_cmd(message):
    chat_id = message.chat.id
    user_data.pop(chat_id, None)

    if check_both_channels(chat_id):
        markup = types.InlineKeyboardMarkup()
        btn_app = types.InlineKeyboardButton("🚀 Open Web Bot", web_app=types.WebAppInfo(url=WEB_APP_URL))
        markup.add(btn_app)

        welcome_text = (
            f"👋 **স্বাগতম, {message.from_user.first_name}!**\n\n"
            "কয়েন বা ডলার সেল করতে নিচের বাটনে চাপ দিয়ে আমাদের ওয়েব বটে প্রবেশ করুন 👇"
        )
        bot.send_message(chat_id, welcome_text, parse_mode="Markdown", reply_markup=markup)
    else:
        markup = types.InlineKeyboardMarkup(row_width=1)
        btn_proof = types.InlineKeyboardButton("📢 ১. পেমেন্ট প্রুফ চ্যানেল", url=PROOF_CHANNEL_LINK)
        btn_main = types.InlineKeyboardButton("🔥 ২. মেইন অফিশিয়াল চ্যানেল", url=MAIN_CHANNEL_LINK)
        btn_verify = types.InlineKeyboardButton("✅ Verify & Continue", callback_data="verify_channels")
        markup.add(btn_proof, btn_main, btn_verify)

        force_text = (
            "⚠️ **জরুরি নোটিশ:**\n\n"
            "বটটি ব্যবহার করতে হলে আপনাকে অবশ্যই নিচের **উভয় চ্যানেলে জয়েন থাকতে হবে**।\n"
            "জয়েন করার পর নিচে **Verify & Continue** বাটনে চাপ দিন:"
        )
        bot.send_message(chat_id, force_text, parse_mode="Markdown", reply_markup=markup)

# ভেরিফাই বাটন হ্যান্ডলার
@bot.callback_query_handler(func=lambda call: call.data == "verify_channels")
def handle_verification(call):
    chat_id = call.message.chat.id
    if check_both_channels(chat_id):
        bot.answer_callback_query(call.id, "✅ ভেরিফিকেশন সফল হয়েছে!")
        
        markup = types.InlineKeyboardMarkup()
        btn_app = types.InlineKeyboardButton("🚀 Open Web Bot", web_app=types.WebAppInfo(url=WEB_APP_URL))
        markup.add(btn_app)

        bot.send_message(chat_id, "🎉 **ভেরিফিকেশন সফল!**\nকয়েন বা ডলার সেল করতে নিচের বাটনে চাপ দিয়ে ওয়েব বটে প্রবেশ করুন 👇", parse_mode="Markdown", reply_markup=markup)
    else:
        bot.answer_callback_query(call.id, "❌ আপনি এখনো উভয় চ্যানেলে জয়েন করেননি! দয়া করে দুটি চ্যানেলেই জয়েন করে আবার চাপ দিন।", show_alert=True)

# অ্যাডমিন রিপ্লাই হ্যান্ডলার (কাস্টমারকে পেমেন্ট প্রুফ পাঠানো)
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

            amt_match = re.search(r'পরিমাণ[:\s]*(.+)', target_text)
            meth_match = re.search(r'মেথড[:\s]*(.+)', target_text)
            amount_info = amt_match.group(1).strip() if amt_match else "কয়েন/ডলার"
            method_info = meth_match.group(1).strip() if meth_match else "বিকাশ/নগদ"

            if message.content_type == 'photo':
                caption = (
                    "✅ আপনার পেমেন্ট সফলভাবে পাঠানো হয়েছে!\n"
                    "উপরে পেমেন্টের স্ক্রিনশট দেওয়া হলো। আমাদের সাথে থাকার জন্য ধন্যবাদ! 💖\n\n"
                    "✍️ **আমাদের সার্ভিস কেমন লাগলো?**\n"
                    "নিচে মেসেজ বক্সে একটি সুন্দর রিভিউ লিখে পাঠান। আপনার রিভিউটি আমাদের পেমেন্ট প্রুফ চ্যানেলে শেয়ার করা হবে!"
                )
                bot.send_photo(customer_id, message.photo[-1].file_id, caption=caption)
            else:
                bot.send_message(customer_id, f"📩 অ্যাডমিনের মেসেজ:\n\n{message.text}\n\n✍️ আমাদের সার্ভিস কেমন লেগেছে? নিচে একটি ছোট রিভিউ লিখে পাঠান।")

            user_data[customer_id] = {
                'step': 'WAIT_REVIEW',
                'amount': amount_info,
                'method': method_info
            }

            bot.reply_to(message, "✅ কাস্টমারের কাছে পেমেন্ট প্রুফ পৌঁছে গেছে এবং রিভিউ চাওয়া হয়েছে!")
        else:
            bot.reply_to(message, "⚠️ কাস্টমারের Telegram ID পাওয়া যায়নি।")
    except Exception as e:
        bot.reply_to(message, f"❌ পাঠানো যায়নি: {str(e)}")

# কাস্টমারের রিভিউ রিসিভ করা এবং সরাসরি @PAYMENT_PROOF_R চ্যানেলে পোস্ট করা
@bot.message_handler(func=lambda msg: True, content_types=['text'])
def handle_review(message):
    chat_id = message.chat.id
    text = message.text.strip()

    if chat_id in user_data and user_data[chat_id].get('step') == 'WAIT_REVIEW':
        review_text = text
        amount_info = user_data[chat_id].get('amount', 'N/A')
        method_info = user_data[chat_id].get('method', 'N/A')
        cust_name = message.from_user.first_name
        cust_user = f"@{message.from_user.username}" if message.from_user.username else "গোপন"

        channel_post = (
            "🌟 **নতুন কাস্টমার রিভিউ ও পেমেন্ট প্রুফ!** 🌟\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 **কাস্টমার:** {cust_name} ({cust_user})\n"
            f"🪙 **লেনদেন:** {amount_info}\n"
            f"💳 **পেমেন্ট মেথড:** {method_info}\n\n"
            "💬 **কাস্টমার রিভিউ:**\n"
            f"_{review_text}_\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "⚡ ১০০% বিশ্বস্ত ও দ্রুততম পেমেন্ট সার্ভিস!"
        )

        markup = types.InlineKeyboardMarkup()
        btn_bot = types.InlineKeyboardButton("🤖 Open Bot / কয়েন সেল করুন", url=f"https://t.me/{BOT_USERNAME}")
        markup.add(btn_bot)

        try:
            bot.send_message(PROOF_CHANNEL_USER, channel_post, parse_mode="Markdown", reply_markup=markup)
            bot.send_message(chat_id, "❤️ অসংখ্য ধন্যবাদ! আপনার মূল্যবান রিভিউটি আমাদের পেমেন্ট প্রুফ চ্যানেলে পোস্ট করা হয়েছে।")
        except Exception:
            bot.send_message(chat_id, "❤️ আপনার রিভিউটি জমা হয়েছে, ধন্যবাদ!")

        user_data.pop(chat_id, None)

bot.infinity_polling()
