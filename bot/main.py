import logging
import os

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from bot.content import FAQ, WELCOME
from bot.leads import save_lead

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("bot")

NAME, BUSINESS, NEED = range(3)


def menu() -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(title, callback_data=f"faq:{key}")] for key, (title, _) in FAQ.items()]
    rows.append([InlineKeyboardButton("Get started", callback_data="lead")])
    return InlineKeyboardMarkup(rows)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(WELCOME, reply_markup=menu())


async def faq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    title, body = FAQ[q.data.split(":", 1)[1]]
    await q.message.reply_text(f"{title}\n\n{body}", reply_markup=menu())


async def lead_entry(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message or update.callback_query.message
    if update.callback_query:
        await update.callback_query.answer()
    await msg.reply_text("Great. What's your name? (/cancel to stop)")
    return NAME


async def got_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["name"] = update.message.text.strip()
    await update.message.reply_text("What's your business, and what does it do?")
    return BUSINESS


async def got_business(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["business"] = update.message.text.strip()
    await update.message.reply_text("What's the one process you most want automated?")
    return NEED


async def got_need(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    lead = {
        "name": context.user_data.get("name"),
        "business": context.user_data.get("business"),
        "need": update.message.text.strip(),
        "telegram_id": u.id,
        "username": u.username,
    }
    save_lead(lead)
    owner = os.environ.get("OWNER_CHAT_ID")
    if owner:
        await context.bot.send_message(
            int(owner),
            f"New lead: {lead['name']} (@{lead['username']})\n"
            f"Business: {lead['business']}\nNeed: {lead['need']}",
        )
    context.user_data.clear()
    await update.message.reply_text("Thanks, we'll be in touch shortly.", reply_markup=menu())
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("Cancelled.", reply_markup=menu())
    return ConversationHandler.END


def build_app(token: str) -> Application:
    app = Application.builder().token(token).build()
    text = filters.TEXT & ~filters.COMMAND
    conv = ConversationHandler(
        entry_points=[CommandHandler("apply", lead_entry), CallbackQueryHandler(lead_entry, pattern="^lead$")],
        states={
            NAME: [MessageHandler(text, got_name)],
            BUSINESS: [MessageHandler(text, got_business)],
            NEED: [MessageHandler(text, got_need)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv)
    app.add_handler(CallbackQueryHandler(faq, pattern="^faq:"))
    return app


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN in the environment (see .env.example).")
    build_app(token).run_polling()


if __name__ == "__main__":
    main()
