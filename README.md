# unrestrict-bot

This is a bot to get content from restricted telegram content.

# Supported Media

- Images
- Video/mp4
- Documents (i'll be sent with 'document' name)

# How it works

Self bot that gets the message, downloads and send it using the bot.

## Getting started

1) Create a copy of `.env.example` named `.env` and fill in your credentials. Do NOT commit real secrets into git.

2) Recommended local setup (Windows - PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3) Download latest 10 media files (example):

```powershell
# make sure .env is filled and virtualenv activated
python scripts/download_latest10.py
```

4) To run the bot (continuous mode):

```powershell
python main.py
```

Notes on limits: using Telegram Bot API has upload/download size limits (e.g. ~50MB). The download script uses a user session so it is not subject to the bot API upload limit.

## Getting the SESSION_STRING
Run `sessionstring.py` and follow the prompts to create your user session string. Keep it private and store it only in `.env`.

# TODO

- Add caching
- Add private chats and channels support

## Quick setup (macOS / zsh)

If you are on macOS with zsh, use the included setup script to create a virtualenv and install dependencies:

```sh
zsh scripts/setup_env.sh
```

The script will create a `.venv` directory, install packages from `requirements.txt`, and copy `.env.example` to `.env` if you don't already have one. Edit `.env` and fill your real credentials before running the bot.

After the env is ready, run:

```sh
python3 main.py
```

Or use Docker / docker-compose as shown above.
