
import os
import threading
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("BOT_TOKEN is missing")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📞 خدمات الاتصال", callback_data="calls")],
        [InlineKeyboardButton("👤 حسابي", callback_data="account")],
        [InlineKeyboardButton("📋 سجل الطلبات", callback_data="history")],
        [InlineKeyboardButton("🎧 الدعم الفني", callback_data="support")],
    ]

    await update.message.reply_text(
        "أهلاً بك في بوت الخدمات!\nاختر من القائمة:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    messages = {
        "calls": "📞 خدمات الاتصال\nالخدمة قيد التجهيز.",
        "account": "👤 حسابك مسجل في البوت.",
        "history": "📋 لا توجد طلبات حالياً.",
        "support": "🎧 للدعم الفني، أرسل رسالتك هنا.",
    }

    await query.message.reply_text(
        messages.get(query.data, "خيار غير معروف.")
    )


async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("وصلتني رسالتك!")


bot = Application.builder().token(TOKEN).build()

bot.add_handler(CommandHandler("start", start))
bot.add_handler(CallbackQueryHandler(buttons))
bot.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply))


web = Flask(__name__)


@web.route("/")
def home():
    return "Telegram Bot is Running!"


threading.Thread(
    target=lambda: bot.run_polling(stop_signals=None),
    daemon=True,
).start()


web.run(
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 10000)),
)
