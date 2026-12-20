
import os
import json
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters
)

ADMIN_ID = 6271644594
DB_FILE = "kinolar.json"

VIDEO, NAME, CODE = range(3)


def load_movies():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_movies(movies):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(movies, f, ensure_ascii=False, indent=4)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        ["🎬 Kino qidirish"],
        ["ℹ️ Ma'lumot"]
    ]
    markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

    await update.message.reply_text(
        "🎬 KINO BOTGA XUSH KELIBSIZ!\n\n"
        "Kino kodini yuboring va kinoni oling.",
        reply_markup=markup
    )


async def add_movie(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ Siz admin emassiz.")
        return ConversationHandler.END

    await update.message.reply_text("🎥 Kino videosini yuboring.")
    return VIDEO


async def get_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    video = update.message.video

    if not video:
        await update.message.reply_text("Iltimos, video yuboring.")
        return VIDEO

    context.user_data["file_id"] = video.file_id
    await update.message.reply_text("📝 Kino nomini yozing:")
    return NAME


async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["movie_name"] = update.message.text.strip()
    await update.message.reply_text("🔢 Kino kodini kiriting:")
    return CODE


async def get_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
    code = update.message.text.strip()
    movies = load_movies()

    if code in movies:
        await update.message.reply_text("Bu kod band. Boshqa kod kiriting:")
        return CODE

    movies[code] = {
        "name": context.user_data["movie_name"],
        "file_id": context.user_data["file_id"]
    }

    save_movies(movies)

    await update.message.reply_text(
        f"✅ Kino saqlandi!\n"
        f"🎬 Nomi: {context.user_data['movie_name']}\n"
        f"🔢 Kodi: {code}"
    )

    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("❌ Bekor qilindi.")
    return ConversationHandler.END


async def message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()

    if text == "ℹ️ Ma'lumot":
        await update.message.reply_text(
            "🎬 Kino kodini yuboring.\nBot kinoni jo'natadi."
        )
        return

    movies = load_movies()

    if text in movies:
        movie = movies[text]
        await update.message.reply_video(
            video=movie["file_id"],
            caption=f"🎬 {movie['name']}\n🔢 Kodi: {text}"
        )
    else:
        await update.message.reply_text("❌ Bunday kino kodi topilmadi.")


def main():
    token = os.environ.get("BOT_TOKEN")

    if not token:
        raise ValueError("BOT_TOKEN sozlanmagan!")

    app = ApplicationBuilder().token(token).build()

    conversation = ConversationHandler(
        entry_points=[CommandHandler("addkino", add_movie)],
        states={
            VIDEO: [MessageHandler(filters.VIDEO, get_video)],
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            CODE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_code)]
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conversation)
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, message)
    )

    app.run_polling()


if __name__ == "__main__":
    main()

