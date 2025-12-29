import os
from pydantic import BaseModel


class Settings(BaseModel):
    bot_token: str
    webhook_base_url: str
    webhook_secret: str
    db_path: str = "./data/bot.db"

    reminder_hour_msk: int = 16
    reminder_minute_msk: int = 0

    @property
    def webhook_path(self) -> str:
        return f"/webhook/{self.webhook_secret}"

    @property
    def webhook_url(self) -> str:
        base = self.webhook_base_url.rstrip("/")
        return f"{base}{self.webhook_path}"


def load_settings() -> Settings:
    bot_token = os.getenv("BOT_TOKEN", "").strip()
    webhook_base_url = os.getenv("WEBHOOK_BASE_URL", "").strip()
    webhook_secret = os.getenv("WEBHOOK_SECRET", "").strip()
    db_path = os.getenv("DB_PATH", "./data/bot.db").strip()

    reminder_hour_msk = int(os.getenv("REMINDER_HOUR_MSK", "16").strip() or "16")
    reminder_minute_msk = int(os.getenv("REMINDER_MINUTE_MSK", "0").strip() or "0")

    if not bot_token:
        raise RuntimeError("Missing required env var BOT_TOKEN")
    if not webhook_base_url:
        raise RuntimeError("Missing required env var WEBHOOK_BASE_URL (public https url of your service)")
    if not webhook_secret:
        raise RuntimeError("Missing required env var WEBHOOK_SECRET")

    return Settings(
        bot_token=bot_token,
        webhook_base_url=webhook_base_url,
        webhook_secret=webhook_secret,
        db_path=db_path,
        reminder_hour_msk=reminder_hour_msk,
        reminder_minute_msk=reminder_minute_msk,
    )
