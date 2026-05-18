"""
MiMo Summarizer Bot — AI-powered Telegram bot for text summarization.

Uses Xiaomi MiMo API (OpenAI-compatible) to summarize articles, documents,
and long text messages into concise, readable summaries.
"""

import os
import logging
from typing import Optional

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from openai import OpenAI

# --- Configuration ---

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
MIMO_API_KEY = os.environ.get("MIMO_API_KEY", "")
MIMO_BASE_URL = os.environ.get("MIMO_BASE_URL", "https://api.xiaomimimo.com/v1")
MIMO_MODEL = os.environ.get("MIMO_MODEL", "MiMo-Reasoning-V2.5")

# --- Logging ---

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# --- MiMo Client ---

client = OpenAI(
    api_key=MIMO_API_KEY,
    base_url=MIMO_BASE_URL,
)

# --- Summarization Logic ---

SYSTEM_PROMPT = """You are a professional text summarizer. Your task is to:
1. Read the provided text carefully
2. Extract the key points and main ideas
3. Produce a clear, concise summary in the same language as the input

Rules:
- Keep summaries under 200 words unless the input is very long
- Preserve the original meaning and tone
- Use bullet points for multiple key points
- If the text is too short to summarize, say so politely
"""


async def summarize_text(text: str) -> str:
    """Send text to MiMo API for summarization."""
    try:
        response = client.chat.completions.create(
            model=MIMO_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Please summarize the following text:\n\n{text}"},
            ],
            temperature=0.3,
            max_tokens=1024,
        )
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"MiMo API error: {e}")
        return f"Error: Could not generate summary. Please try again later."


# --- Bot Handlers ---


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command."""
    welcome = (
        "Hi! I'm MiMo Summarizer Bot.\n\n"
        "Send me any text, article, or long message and I'll summarize it "
        "into key points using Xiaomi MiMo AI.\n\n"
        "Commands:\n"
        "/start - Show this message\n"
        "/help - Usage instructions\n"
        "/model - Show current AI model info\n\n"
        "Just paste or forward any text to get started!"
    )
    await update.message.reply_text(welcome)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help command."""
    help_text = (
        "How to use:\n\n"
        "1. Send or forward any text message to me\n"
        "2. I'll analyze it using Xiaomi MiMo AI\n"
        "3. You'll receive a concise summary\n\n"
        "Tips:\n"
        "- Works best with 100+ words of text\n"
        "- Supports multiple languages\n"
        "- Forward news articles, emails, or documents\n"
        "- Very short texts may not need summarization"
    )
    await update.message.reply_text(help_text)


async def model_info(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /model command."""
    info = (
        f"Current AI Backend:\n\n"
        f"Provider: Xiaomi MiMo\n"
        f"Model: {MIMO_MODEL}\n"
        f"API: OpenAI-compatible endpoint\n"
        f"Capabilities: Reasoning, summarization, multilingual"
    )
    await update.message.reply_text(info)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming text messages — summarize them."""
    from url_extractor import extract_urls, extract_article_text

    text = update.message.text

    if not text or len(text.strip()) < 20:
        await update.message.reply_text(
            "Please send a longer text (at least a few sentences) for me to summarize."
        )
        return

    # Send typing indicator
    await update.message.chat.send_action("typing")

    # Check if message contains URLs — fetch article content
    urls = extract_urls(text)
    if urls:
        article_text = await extract_article_text(urls[0])
        if article_text:
            text = article_text

    # Generate summary
    summary = await summarize_text(text)

    await update.message.reply_text(f"Summary:\n\n{summary}")


# --- Main ---


def main() -> None:
    """Start the bot."""
    if not TELEGRAM_BOT_TOKEN:
        raise ValueError("TELEGRAM_BOT_TOKEN environment variable is required")
    if not MIMO_API_KEY:
        raise ValueError("MIMO_API_KEY environment variable is required")

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Register handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("model", model_info))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Bot started. Listening for messages...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
