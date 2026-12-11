import os
import re
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import telebot
from telebot import types

# Render 24/7 Live Server
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running 24/7!")

def run_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    server.serve_forever()

threading.Thread(target=run_health_server, daemon=True).start()

# ========================================================
# ----------------- Configuration Details -----------------
# ========================================================
BOT_TOKEN = "8657267350:AAENH7feCa9rUQaSJtyCT9Xp8oluzLSdX7I"
ADMIN_IDS = [2012334358, 8608936185]
BOT_USERNAME = "MOINRAJEXBOT"
WEB_APP_URL = "https://mdohidali3322-cell.github.io/topcoin-store/"

PROOF_CHANNEL_USER = "@PAYMENT_PROOF_R"
PROOF_CHANNEL_LINK = "https://t.me/PAYMENT_PROOF_R"

MAIN_CHANNEL_USER = "@Moin_Raj13"
MAIN_CHANNEL_LINK = "https://t.me/Moin_Raj13"
# ========================================================

bot = telebot.TeleBot(BOT_TOKEN)
user_data = {}

# Check membership function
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

# /start Command (Matching Screenshot Layout)
@bot.message_handler(commands=['start'])
def start_cmd(message):
    chat_id = message.chat.id
    user_data.pop(chat_id, None)

    # Inline buttons layout like screenshot
    markup = types.InlineKeyboardMarkup()
    btn_main = types.InlineKeyboardButton("📢 Main Channel ↗", url=MAIN_CHANNEL_LINK)
    btn_proof = types.InlineKeyboardButton("🧾 Payment Proof ↗", url=PROOF_CHANNEL_LINK)
    markup.row(btn_main, btn_proof)
    btn_verify = types.InlineKeyboardButton("✅ Verify / Joined", callback_data="verify_channels")
    markup.row(btn_verify)

    restricted_text = (
        "🚨 *Access Restricted!*\n\n"
        "To use this bot, please join our channels below first.\n\n"
        "Tap the buttons below to join, then press *Verify / Joined*:"
    )
    bot.send_message(chat_id, restricted_text, parse_mode="Markdown", reply_markup=markup)

# Verify / Joined Button Callback
@bot.callback_query_handler(func=lambda call: call.data == "verify_channels")
def handle_verification(call):
    chat_id = call.message.chat.id
    if check_both_channels(chat_id):
        bot.answer_callback_query(call.id, "✅ Verified successfully!")
        
        markup = types.InlineKeyboardMarkup()
        btn_app = types.InlineKeyboardButton("🚀 Open Web Bot", web_app=types.WebAppInfo(url=WEB_APP_URL))
        markup.add(btn_app)

        bot.send_message(
            chat_id, 
            "🎉 *Access Granted!*\n\nWelcome to M.R. Official Bot.\nTap the button below to start trading:", 
            parse_mode="Markdown", 
            reply_markup=markup
        )
    else:
        bot.answer_callback_query(
            call.id, 
            "❌ Access Denied! Please join both channels first, then tap Verify.", 
            show_alert=True
        )

# Admin Reply Handler (Forward Payment Proof to Customer)
@bot.message_handler(func=lambda msg: msg.chat.id in ADMIN_IDS and msg.reply_to_message is not None, content_types=['photo', 'text'])
def admin_reply_to_customer(message):
    try:
        reply_msg = message.reply_to_message
        target_text = reply_msg.caption if reply_msg.caption else reply_msg.text
        if not target_text:
            bot.reply_to(message, "⚠️ Please reply to the message containing the customer's Telegram ID.")
            return

        match = re.search(r'ID[:\s]*`?(\d+)`?', target_text)
        if match:
            customer_id = int(match.group(1))

            amt_match = re.search(r'পরিমাণ[:\s]*(.+)', target_text)
            meth_match = re.search(r'মেথড[:\s]*(.+)', target_text)
            amount_info = amt_match.group(1).strip() if amt_match else "Coins/Dollar"
            method_info = meth_match.group(1).strip() if meth_match else "bKash/Nagad"

            if message.content_type == 'photo':
                caption = (
                    "✅ *Your payment has been completed successfully!*\n\n"
                    "Payment receipt is attached above. Thank you for using our service! 💖\n\n"
                    "✍️ *How was your experience?*\n"
                    "Please reply with a review message. It will be posted on our Payment Proof channel!"
                )
                bot.send_photo(customer_id, message.photo[-1].file_id, caption=caption, parse_mode="Markdown")
            else:
                bot.send_message(customer_id, f"📩 Admin Message:\n\n{message.text}\n\n✍️ Please reply with a short review!")

            user_data[customer_id] = {
                'step': 'WAIT_REVIEW',
                'amount': amount_info,
                'method': method_info
            }

            bot.reply_to(message, "✅ Payment proof sent to the customer! Review requested.")
        else:
            bot.reply_to(message, "⚠️ Customer Telegram ID not found in this message.")
    except Exception as e:
        bot.reply_to(message, f"❌ Failed to send: {str(e)}")

# Review Receiver & Channel Auto-Post
@bot.message_handler(func=lambda msg: True, content_types=['text'])
def handle_review(message):
    chat_id = message.chat.id
    text = message.text.strip()

    if chat_id in user_data and user_data[chat_id].get('step') == 'WAIT_REVIEW':
        review_text = text
        amount_info = user_data[chat_id].get('amount', 'N/A')
        method_info = user_data[chat_id].get('method', 'N/A')
        cust_name = message.from_user.first_name
        cust_user = f"@{message.from_user.username}" if message.from_user.username else "Hidden"

        channel_post = (
            "🌟 *New Customer Review & Payment Proof!* 🌟\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            f"👤 *Customer:* {cust_name} ({cust_user})\n"
            f"🪙 *Order:* {amount_info}\n"
            f"💳 *Method:* {method_info}\n\n"
            "💬 *Review:*\n"
            f"_{review_text}_\n"
            "━━━━━━━━━━━━━━━━━━━━\n"
            "⚡ 100% Trusted & Instant Payment Service!"
        )

        markup = types.InlineKeyboardMarkup()
        btn_bot = types.InlineKeyboardButton("🤖 Open Bot / Trade Now", url=f"https://t.me/{BOT_USERNAME}")
        markup.add(btn_bot)

        try:
            bot.send_message(PROOF_CHANNEL_USER, channel_post, parse_mode="Markdown", reply_markup=markup)
            bot.send_message(chat_id, "❤️ Thank you! Your review has been posted to our Payment Proof channel.")
        except Exception:
            bot.send_message(chat_id, "❤️ Thank you! Your review has been submitted.")

        user_data.pop(chat_id, None)

bot.infinity_polling()
