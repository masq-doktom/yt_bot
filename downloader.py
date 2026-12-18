import uuid
from pathlib import Path
import yt_dlp
from config import DOWNLOAD_DIR, FFMPEG_LOCATION,DENO_EXE

DENO_EXE = r"C:\Users\PC\.deno\bin\deno.exe"


def is_youtube_url(url: str) -> bool:
    url = url.lower().strip()
    return any(host in url for host in ("youtube.com/watch", "youtu.be/", "youtube.com/shorts/"))


def _base_ydl_opts() -> dict:
    opts = {
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "noprogress": True,
        "js_runtimes": {"deno": {"path": DENO_EXE}},
        "remote_components": ["ejs:github"],
    }
    if FFMPEG_LOCATION:
        opts["ffmpeg_location"] = FFMPEG_LOCATION
    return opts


def get_video_info(url: str) -> dict:
    ydl_opts = _base_ydl_opts()
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        return {
            "id": info.get("id"),
            "title": info.get("title", "video"),
            "duration": info.get("duration", 0),
        }


def download_media(url: str, mode: str) -> Path:
    """
    mode:
      - 'audio' -> MP3 (192kbps, 44.1kHz, stereo)
      - '360' / '720' / '1080' -> MP4 (compatible H.264 + AAC + faststart)
    """
    job_id = uuid.uuid4().hex[:10]
    out_tmpl = str(DOWNLOAD_DIR / f"{job_id}.%(ext)s")
    base = _base_ydl_opts()

    if mode == "audio":
        ydl_opts = {
            **base,
            "format": "bestaudio/best",
            "outtmpl": out_tmpl,
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }
            ],
            "postprocessor_args": {
                "FFmpegExtractAudio": ["-ar", "44100", "-ac", "2"],
            },
        }
    else:
        height = int(mode)
        ydl_opts = {
            **base,
            "format": (
                f"bv*[height<={height}][vcodec^=avc1]+ba[acodec^=mp4a]/"
                f"bv*[height<={height}]+ba/"
                f"b[height<={height}]/best"
            ),
            "outtmpl": out_tmpl,
            "merge_output_format": "mp4",
            "postprocessor_args": {
                "Merger": [
                    "-c:v",
                    "libx264",
                    "-preset",
                    "veryfast",
                    "-crf",
                    "23",
                    "-c:a",
                    "aac",
                    "-movflags",
                    "+faststart",
                ],
            },
        }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        downloaded = Path(ydl.prepare_filename(info))
        if mode == "audio":
            downloaded = downloaded.with_suffix(".mp3")
        elif not downloaded.exists():
            downloaded = downloaded.with_suffix(".mp4")
        return downloaded