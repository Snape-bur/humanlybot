import os
import sys
import logging
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

from dotenv import load_dotenv
from limits import can_use
from humanizer import humanize
from config import USE_OPENAI, BOT_NAME, MAX_TEXT_LENGTH

# --------------------------------------------------
# Environment & Logging Setup
# --------------------------------------------------

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise RuntimeError("❌ BOT_TOKEN is not set in environment variables")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    stream=sys.stdout,
)

logger = logging.getLogger(__name__)

# --------------------------------------------------
# Command Handlers
# --------------------------------------------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"👋 Welcome to {BOT_NAME}!\n\n"
        "Send me text and I’ll rewrite it in a more natural, human style ✍️\n\n"
        "🆓 Free limit: 5 messages/day\n"
        "🔒 We don’t store your messages."
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📌 How to use:\n"
        "- Send any text\n"
        "- I rewrite it to sound more human\n\n"
        "Commands:\n"
        "/usage – check remaining messages\n"
        "/about – about this bot"
    )


async def usage(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # ⚠️ Does NOT consume quota
    from limits import _user_usage

    user_id = update.effective_user.id
    data = _user_usage.get(user_id)
    remaining = 5 if not data else max(0, 5 - data["count"])

    await update.message.reply_text(
        f"📊 Messages remaining today: {remaining}"
    )


async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"{BOT_NAME} helps students and professionals rewrite AI-sounding text "
        "into natural human language.\n\n"
        "Built with ❤️"
    )

# --------------------------------------------------
# Message Handler
# --------------------------------------------------

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text

    if not text or not text.strip():
        await update.message.reply_text("Please send some text 🙂")
        return

    if len(text) > MAX_TEXT_LENGTH:
        await update.message.reply_text("Text is too long. Please shorten it.")
        return

    allowed, remaining = can_use(user_id)
    if not allowed:
        await update.message.reply_text(
            "🚫 Daily limit reached (5 messages).\nCome back tomorrow 🙂"
        )
        return

    logger.info("Processed message from user %s", user_id)

    result = humanize(text)

    await update.message.reply_text(
        f"✍️ Humanized text:\n\n{result}\n\n"
        f"📩 Remaining today: {remaining}"
    )

# --------------------------------------------------
# Global Error Handler (CRITICAL)
# --------------------------------------------------

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.error(
        "Exception while handling an update:",
        exc_info=context.error
    )

# --------------------------------------------------
# App Entry Point
# --------------------------------------------------

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("usage", usage))
    app.add_handler(CommandHandler("about", about))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    app.add_error_handler(error_handler)

    logger.info("🤖 HumanlyBot started successfully")
    app.run_polling(close_loop=False)


if __name__ == "__main__":
    main()
