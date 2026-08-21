"""
Polling-based Telegram bot for VPS deployment.

Replies once with a fixed message to each new chat, then stays silent for
any further messages from that same chat -- avoiding a repeat-reply loop.

Setup:
1. pip install python-telegram-bot
2. Get a token from @BotFather on Telegram (send /newbot)
3. Paste your token below (or use an environment variable, see note at bottom)
4. Run: python bot.py
"""

from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters
import json
import os

# ---- Your bot token from BotFather ----
BOT_TOKEN = "sampletoken"

# ---- The single message the bot will send back ----
REPLY_MESSAGE = """

                Sample reply message



                """

# ---- File used to remember who has already been replied to ----
# Kept on disk (not just in memory) so a VPS reboot or a script restart
# doesn't cause everyone to get re-messaged from scratch.
REPLIED_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "replied_users.json")


def load_replied():
    if os.path.exists(REPLIED_FILE):
        with open(REPLIED_FILE, "r") as f:
            return set(json.load(f))
    return set()


def save_replied(replied_set):
    with open(REPLIED_FILE, "w") as f:
        json.dump(list(replied_set), f)


# Loaded once at startup, then kept in memory and written back to disk
# whenever a new chat gets its first reply.
replied_users = load_replied()


async def reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id

    if chat_id not in replied_users:
        await update.message.reply_text(REPLY_MESSAGE)
        replied_users.add(chat_id)
        save_replied(replied_users)
    # else: already replied to this chat before -- stay silent


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.ALL, reply))
    print("Bot is running... press Ctrl+C to stop.")
    app.run_polling()


if __name__ == "__main__":
    main()

# ---------------------------------------------------------------------------
# Tip: instead of hardcoding BOT_TOKEN above, you can keep it out of your code:
#
#   import os
#   BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
#
# Then run with:  TELEGRAM_BOT_TOKEN=123456:ABC... python bot.py
# ---------------------------------------------------------------------------
