
import os
import json
from telegram import (
    Update,
    ReplyKeyboardMarkup,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    ContextTypes,
    filters
)

ADMIN_ID = 6271644594
CHANNEL = "@rkhmtv_oo1"
CHANNEL_LINK = "https://t.me/rkhmtv_oo1"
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


async def is_subscribed(user_id, bot):
    member = await bot.get_chat_member(CHANNEL, user_id)
    return member.status in ("member", "administrator", "creator")


async def check_subscription(update, context):
    user_id = update.effective_user.id

    try:
        subscribed = await is_subscribed(user_id, context.bot)
    except Exception:
        await update.effective_message.reply_text(
            "Obunani tekshirishda xatolik. Bot kanal administratori ekanini tekshiring."
        )
        return False

    if not subscribed:
        keyboard = [
            [InlineKeyboardButton("📢 Kanalga obuna bo'lish",
                                  url=CHANNEL_LINK)],
            [InlineKeyboardButton("✅ Obunani tekshirish",
                                  callback_data="check_sub")]
        ]
        await update.effective_message.reply_text(
            "🎬 Botdan foydalanish uchun kanalimizga obuna bo'ling!",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return False

    return True


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_subscription(update, context):
        return

    keyboard = [
        ["🎬 Kino qidirish"],
        ["ℹ️ Ma'lumot"]
    ]

    if update.effective_user.id == ADMIN_ID:
        keyboard.append(["➕ Kino yuklash"])

    await update.message.reply_text(
        "🎬 KINO BOTGA XUSH KELIBSIZ!",
        reply_markup=ReplyKeyboardMarkup(
            keyboard, resize_keyboard=True
        )
    )


async def subscription_callback(update, context):
    query = update.callback_query
    await query.answer()

    try:
        subscribed = await is_subscribed(
            query.from_user.id, context.bot
        )
    except Exception:
        await query.edit_message_text(
            "Tekshirishda xatolik. Keyinroq urinib ko'ring."
        )
        return

    if subscribed:
        await query.edit_message_text(
            "✅ Obuna tasdiqlandi! Botga /start yuboring."
        )
    else:
        await query.answer(
            "Avval kanalga obuna bo'ling!",
            show_alert=True
        )


async def add_movie(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return ConversationHandler.END

    if not await check_subscription(update, context):
        return ConversationHandler.END

    await update.message.reply_text("🎥 Kino videosini yuboring.")
    return VIDEO


async def get_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.video:
        await update.message.reply_text("Video yuboring.")
        return VIDEO

    context.user_data["file_id"] = update.message.video.file_id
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
        await update.message.reply_text(
            "Bu kod band. Boshqa kod kiriting:"
        )
        return CODE

    movies[code] = {
        "name": context.user_data["movie_name"],
        "file_id": context.user_data["file_id"]
    }
    save_movies(movies)

    context.user_data.clear()

    await update.message.reply_text(
        f"✅ Kino saqlandi!\n"
        f"🎬 Nomi: {movies[code]['name']}\n"
        f"🔢 Kodi: {code}"
    )
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("Bekor qilindi.")
    return ConversationHandler.END


async def message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await check_subscription(update, context):
        return

    text = update.message.text.strip()

    if text == "ℹ️ Ma'lumot":
        await update.message.reply_text(
            "🎬 Kino kodini yuboring va kinoni oling."
        )
        return

    if text in ("🎬 Kino qidirish", "🎬 Kino qidirish"):
        await update.message.reply_text("🔢 Kino kodini yuboring:")
        return

    movies = load_movies()

    if text in movies:
        movie = movies[text]
        await update.message.reply_video(
            video=movie["file_id"],
            caption=f"🎬 {movie['name']}\n🔢 Kodi: {text}"
        )
    else:
        await update.message.reply_text(
            "❌ Bunday kino kodi topilmadi."
        )


def main():
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise ValueError("BOT_TOKEN sozlanmagan!")

    app = ApplicationBuilder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        CallbackQueryHandler(
            subscription_callback, pattern="^check_sub$"
        )
    )

    conversation = ConversationHandler(
        entry_points=[
            CommandHandler("addkino", add_movie),
            MessageHandler(
                filters.Regex("^➕ Kino yuklash$"), add_movie
            )
        ],
        states={
            VIDEO: [MessageHandler(filters.VIDEO, get_video)],
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            CODE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_code)]
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )

    app.add_handler(conversation)
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, message)
    )

    app.run_polling()


if __name__ == "__main__":
    main()

