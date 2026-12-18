

import os
import threading
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, ContextTypes, filters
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
        "أهلاً بك في خدمات الاتصالات!",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "calls":
        keyboard = [
            [InlineKeyboardButton("🇵🇸 فلسطين", callback_data="palestine")],
            [InlineKeyboardButton("🇮🇱 إسرائيل", callback_data="israel")],
            [InlineKeyboardButton("⬅️ رجوع", callback_data="home")],
        ]
        await query.message.reply_text(
            "اختر وجهة الاتصال:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )


    elif query.data in ("palestine", "israel"):
        country = "فلسطين" if query.data == "palestine" else "إسرائيل"

        keyboard = [
            [InlineKeyboardButton("📞 تفاصيل المكالمة", callback_data="call_info")],
            [InlineKeyboardButton("💰 الأسعار", callback_data="prices")],
            [InlineKeyboardButton("🔐 الخصوصية", callback_data="privacy")],
            [InlineKeyboardButton("⬅️ رجوع للدول", callback_data="calls")],
        ]

        context.user_data["country"] = country

        await query.message.reply_text(
            f"🌍 الوجهة: {country}\n"
            "اختر الخدمة التي تريد معرفة تفاصيلها:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif query.data == "call_info":
        keyboard = [
            [InlineKeyboardButton("📱 إدخال رقم الهاتف", callback_data="enter_number")]
        ]

        await query.message.reply_text(
            "📞 تفاصيل المكالمة\n"
            "الخدمة قيد التجهيز.\n"
            "يمكنك تجهيز رقم للتأكد من صحة تنسيقه.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif query.data == "enter_number":
        context.user_data["waiting_number"] = True
        await query.message.reply_text(
            "أدخل رقم الهاتف بصيغة دولية.\n"
            "لن يتم الاتصال بهذا الرقم."
        )
        )

    elif query.data == "prices":
        await query.message.reply_text(
            "💰 الأسعار\n"
            "سيتم عرض التكلفة بعد التحقق من مزود الخدمة."
        )

    elif query.data == "privacy":
        await query.message.reply_text(
            "🔐 الخصوصية\n"
            "لن نعرض رقمك الشخصي للطرف الآخر عبر خدمة معتمدة، "
            "مع توضيح رقم الخدمة وهوية الجهة المتصلة."
        )

    elif query.data == "account":
        await query.message.reply_text("👤 حسابك مسجل في البوت.")

    elif query.data == "history":
        await query.message.reply_text("📋 لا توجد طلبات حالياً.")

    elif query.data == "support":
        await query.message.reply_text("🎧 أرسل رسالتك للدعم الفني.")

    elif query.data == "home":
        await start_from_button(query)


async def start_from_button(query):
    keyboard = [
        [InlineKeyboardButton("📞 خدمات الاتصال", callback_data="calls")],
        [InlineKeyboardButton("👤 حسابي", callback_data="account")],
        [InlineKeyboardButton("📋 سجل الطلبات", callback_data="history")],
        [InlineKeyboardButton("🎧 الدعم الفني", callback_data="support")],
    ]
    await query.message.reply_text(
        "القائمة الرئيسية:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("waiting_number"):
        number = update.message.text.strip()

        if not number.startswith("+") or not number[1:].isdigit():
            await update.message.reply_text(
                "الرقم غير صحيح. استخدم الصيغة الدولية مثل +970123456789"
            )
            return

        context.user_data["waiting_number"] = False

        await update.message.reply_text(
            "تم استلام الرقم والتحقق من تنسيقه فقط.\n"
            "لم يتم إجراء أي اتصال."
        )
        return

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
    daemon=True
).start()

web.run(
    host="0.0.0.0",
    port=int(os.environ.get("PORT", 10000))
)
