import os
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        ["📋 Menyu", "ℹ️ Ma'lumot"],
        ["📞 Aloqa"]
    ]

    markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )

    await update.message.reply_text(
        "Assalomu alaykum! Botimizga xush kelibsiz! 🤖",
        reply_markup=markup
    )

async def message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == "📋 Menyu":
        await update.message.reply_text("Menyu bo'limiga xush kelibsiz!")
    elif text == "ℹ️ Ma'lumot":
        await update.message.reply_text("Bu bizning Telegram botimiz.")
    elif text == "📞 Aloqa":
        await update.message.reply_text("Biz bilan bog'lanishingiz mumkin.")
    else:
        await update.message.reply_text("Kerakli tugmani tanlang.")

def main():
    token = os.environ.get("BOT_TOKEN")

    if not token:
        raise ValueError("BOT_TOKEN sozlanmagan!")

    app = ApplicationBuilder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message))

    app.run_polling()

if __name__ == "__main__":
    main()
