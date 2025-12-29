import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from telegram import Update

from .config import load_settings, Settings
from .db import init_db
from .bot import build_application
from .scheduler import setup_scheduler

logger = logging.getLogger("status_reminder_bot")
logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings: Settings = load_settings()
    init_db(settings.db_path)

    tg_app = build_application(settings)

    app.state.settings = settings
    app.state.tg_app = tg_app
    app.state.scheduler = None

    await tg_app.initialize()
    await tg_app.start()

    await tg_app.bot.set_webhook(
        url=settings.webhook_url,
        drop_pending_updates=True,
    )
    logger.info("Webhook set to %s", settings.webhook_url)

    app.state.scheduler = setup_scheduler(tg_app)
    logger.info("Scheduler started (Europe/Moscow)")

    try:
        yield
    finally:
        try:
            if app.state.scheduler:
                app.state.scheduler.shutdown(wait=False)
        except Exception:
            pass

        try:
            await tg_app.bot.delete_webhook(drop_pending_updates=False)
        except Exception:
            pass

        await tg_app.stop()
        await tg_app.shutdown()
        logger.info("Shutdown complete")


app = FastAPI(lifespan=lifespan)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.post("/webhook/{secret}")
async def telegram_webhook(secret: str, request: Request) -> Response:
    settings: Settings = request.app.state.settings
    if secret != settings.webhook_secret:
        return Response(status_code=403)

    data = await request.json()
    tg_app = request.app.state.tg_app
    update = Update.de_json(data, tg_app.bot)

    await tg_app.process_update(update)
    return Response(status_code=200)
