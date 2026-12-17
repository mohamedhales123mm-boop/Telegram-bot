import os
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك! 🤖 البوت يعمل بنجاح."
    )

async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❤️ وصلتني رسالتك!"
    )

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("BOT_TOKEN is missing")

app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply))

print("البوت يعمل الآن...")
import threading
from flask import Flask

web = Flask(__name__)

@web.route("/")
def home():
    return "Telegram Bot is Running!"

threading.Thread(
    target=lambda: app.run_polling(stop_signals=None),
    daemon=True
).start()

web.run(
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 10000))
)
