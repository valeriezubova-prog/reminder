from zoneinfo import ZoneInfo

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from telegram.ext import Application

from .config import Settings
from .db import get_meta, set_meta
from .messages import pick_reminder

MOSCOW_TZ = ZoneInfo("Europe/Moscow")

TARGET_CHAT_ID_KEY = "target_chat_id"
LAST_REMINDER_KEY = "last_reminder_text"


async def send_reminder_now(app: Application) -> None:
    settings: Settings = app.bot_data["settings"]

    chat_id_raw = get_meta(settings.db_path, TARGET_CHAT_ID_KEY)
    if not chat_id_raw:
        return
    try:
        chat_id = int(chat_id_raw)
    except ValueError:
        return

    last = get_meta(settings.db_path, LAST_REMINDER_KEY)
    text = pick_reminder(last)
    set_meta(settings.db_path, LAST_REMINDER_KEY, text)

    try:
        await app.bot.send_message(chat_id=chat_id, text=text)
    except Exception:
        return


def setup_scheduler(app: Application) -> AsyncIOScheduler:
    settings: Settings = app.bot_data["settings"]

    scheduler = AsyncIOScheduler(timezone=MOSCOW_TZ)

    trigger = CronTrigger(
        day_of_week="fri",
        hour=settings.reminder_hour_msk,
        minute=settings.reminder_minute_msk,
        timezone=MOSCOW_TZ,
    )

    scheduler.add_job(
        lambda: send_reminder_now(app),
        trigger=trigger,
        id="weekly_status_reminder",
        replace_existing=True,
        misfire_grace_time=60 * 60,
    )
    scheduler.start()
    return scheduler
