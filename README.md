# Language Exercise Bot
> Proof of concept Telegram bot for practicing language

![](readme/preview.png)

## Features
The bot can either send words from a vocabulary to get checked or use an LLM to generate sentences to be translated (and check translations).

## How to use

### Setup environment
Add the following environment variables to your environment (or .env file):
```yml
# For the Telegram Bot
BOT_TOKEN=...
USER_ID=... # Telegram user ID
OPENROUTER_KEY=...
```

You can get the `OPENROUTER_KEY` (for the LLM) from https://openrouter.ai/api/v1

### Run the bot
You can host or run the bot by running:
```sh
pip install -r requirements.txt
run bot.py
```