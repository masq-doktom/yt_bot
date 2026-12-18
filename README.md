# YouTube Telegram Downloader Bot

Modular Python Telegram bot built with `python-telegram-bot`, `yt-dlp`, `FFmpeg`, and `Deno` to download YouTube videos and audio with universal media compatibility, per-user daily quotas, and automatic temporary file cleanup.

## Features
- **Video Downloads (MP4):** Merged and normalized to `H.264` (`avc1`) and `AAC` (`mp4a`) for broad playback across Windows 10 and standard players.
- **Audio Extraction (MP3):** Converted to standard `192 kbps`, `44.1 kHz` MP3.
- **YouTube Challenge Solving:** Configured with `Deno` (`js_runtimes`) and `remote_components` (`ejs:github`) to handle `403 Forbidden`, format, and timeout issues.
- **Rate Limiting:** SQLite-backed daily usage quota (`usage.db`, controlled via `DAILY_LIMIT`).
- **Size Guard & Cleanup:** Enforces `MAX_FILE_MB` and cleans up temporary artifacts in `downloads/` via `cleanup.py`.

## Project Structure
- `main.py` — Bot entry point and application lifecycle.
- `config.py` — Environment loading and path configuration (`FFMPEG_LOCATION`, `DENO_EXE`, limits).
- `handlers.py` — Telegram command, link, and callback handlers.
- `keyboards.py` — Inline keyboards for quality and format selection.
- `downloader.py` — `yt-dlp` info fetching, download, and FFmpeg post-processing.
- `rate_limit.py` — SQLite daily quota checks and increments.
- `cleanup.py` — Temporary file removal helpers.
- `requirements.txt` — Python dependencies.
- `.env.example` — Environment variable template.

## Prerequisites
- Python 3.11+
- `FFmpeg` (`ffmpeg.exe` and `ffprobe.exe`)
- `Deno` (`deno.exe`)

## Setup
1. Create and activate a virtual environment:
   ```cmd
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt

.env
BOT_TOKEN=your_bot_token_here
DOWNLOAD_DIR=downloads
MAX_FILE_MB=50
DAILY_LIMIT=5
FFMPEG_LOCATION=D:\ffmpeg-9.1-essentials_build\bin
DENO_EXE=C:\Users\PC\.deno\bin\deno.exe

run the bot
python main.py

