from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
DOWNLOAD_DIR = Path(os.getenv("DOWNLOAD_DIR", "downloads"))
MAX_FILE_MB = int(os.getenv("MAX_FILE_MB", "50"))
DAILY_LIMIT = int(os.getenv("DAILY_LIMIT", "5"))
FFMPEG_LOCATION = os.getenv("FFMPEG_LOCATION", "").strip()
DENO_EXE = os.getenv("DENO_EXE", "").strip() or str(Path.home() / ".deno" / "bin" / "deno.exe")