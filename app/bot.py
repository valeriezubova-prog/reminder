from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from .config import Settings
from .db import get_meta, set_meta

TARGET_CHAT_ID_KEY = "target_chat_id"


def build_application(settings: Settings) -> Application:
    app = Application.builder().token(settings.bot_token).build()
    app.bot_data["settings"] = settings

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("setup", cmd_setup))
    app.add_handler(CommandHandler("where", cmd_where))
    app.add_handler(CommandHandler("test", cmd_test))

    return app


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "Привет. Я бот‑напоминалка про еженедельный статус.\n\n"
        "Добавьте меня в групповой чат и выполните /setup в этом чате.\n\n"
        "Команды:\n"
        "• /setup — запомнить текущий чат как целевой\n"
        "• /where — показать, какой чат настроен\n"
        "• /test — тестовое напоминание в настроенный чат\n"
        "• /help — справка\n"
    )
    if update.message:
        await update.message.reply_text(text)


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await cmd_start(update, context)


async def cmd_setup(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    settings: Settings = context.application.bot_data["settings"]
    if not update.effective_chat or not update.message:
        return

    # Команду /setup нужно выполнять именно в целевом чате.
    chat_id = update.effective_chat.id
    set_meta(settings.db_path, TARGET_CHAT_ID_KEY, str(chat_id))

    await update.message.reply_text(
        "Готово. Этот чат настроен как целевой.\n"
        "Теперь я буду присылать сюда напоминание каждую пятницу в 16:00 по Москве."
    )


async def cmd_where(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    settings: Settings = context.application.bot_data["settings"]
    if not update.message:
        return
    v = get_meta(settings.db_path, TARGET_CHAT_ID_KEY)
    if not v:
        await update.message.reply_text("Целевой чат ещё не настроен. Выполните /setup в нужном чате.")
        return
    await update.message.reply_text(f"Сейчас целевой chat_id: {v}")


async def cmd_test(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    from .scheduler import send_reminder_now

    if not update.message:
        return

    await update.message.reply_text("Ок, отправляю тестовое напоминание в настроенный чат (если настроен).")
    await send_reminder_now(context.application)
