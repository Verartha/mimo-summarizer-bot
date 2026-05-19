# MiMo Summarizer Bot

An AI-powered Telegram bot that summarizes text, articles, and documents using **Xiaomi MiMo** large language model via its OpenAI-compatible API.

## Features

- **Instant Summarization** — Send any text and get a concise summary in seconds
- **Multilingual Support** — Summarizes text in any language, responds in the same language
- **Powered by MiMo V2.5** — Uses Xiaomi's latest reasoning model for high-quality summaries
- **Simple Interface** — Just paste text, no commands needed

## Architecture

```
User → Telegram Bot → MiMo API (OpenAI-compatible) → Summary Response
```

The bot uses the OpenAI Python SDK pointed at MiMo's API endpoint, making it easy to switch between MiMo model variants (Reasoning, Multimodal, etc.).

## Setup

### Prerequisites

- Python 3.10+
- Telegram Bot Token (from [@BotFather](https://t.me/BotFather))
- Xiaomi MiMo API Key (from [MiMo Platform](https://platform.xiaomimimo.com))

### Installation

```bash
git clone https://github.com/Verartha/mimo-summarizer-bot.git
cd mimo-summarizer-bot
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your credentials
```

### Running

```bash
python bot.py
```

Or with Docker:

```bash
docker build -t mimo-summarizer-bot .
docker run --env-file .env mimo-summarizer-bot
```

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `TELEGRAM_BOT_TOKEN` | Bot token from BotFather | Required |
| `MIMO_API_KEY` | MiMo API key | Required |
| `MIMO_BASE_URL` | MiMo API endpoint | `https://api.xiaomimimo.com/v1` |
| `MIMO_MODEL` | Model to use | `MiMo-Reasoning-V2.5` |

## Usage

1. Start the bot: `/start`
2. Send or forward any text message
3. Receive a concise summary

### Commands

- `/start` — Welcome message and instructions
- `/help` — Usage guide
- `/model` — Show current AI model info

## Why MiMo?

Xiaomi MiMo V2.5 offers:
- Strong reasoning capabilities for understanding complex text
- Multilingual proficiency
- Fast inference with competitive pricing
- OpenAI-compatible API for easy integration

## License

MIT
