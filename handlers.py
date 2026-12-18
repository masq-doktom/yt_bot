import asyncio
import uuid
from pathlib import Path
from telegram import Update
from telegram.ext import ContextTypes

from config import MAX_FILE_MB, DAILY_LIMIT
from rate_limit import get_remaining, consume_quota
from downloader import is_youtube_url, get_video_info, download_media
from keyboards import build_quality_keyboard
from cleanup import remove_file

# تخزين مؤقت للروابط بدل وضع الرابط داخل callback_data (لتفادي حد 64 بايت في تليجرام)
URL_STORE: dict[str, str] = {}


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "أهلاً بك! أرسل رابط فيديو أو Shorts من يوتيوب وسأعرض لك خيارات التحميل (فيديو أو MP3)."
    )


async def handle_url(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (update.message.text or "").strip()
    if not is_youtube_url(text):
        await update.message.reply_text("من فضلك أرسل رابط يوتيوب صحيح.")
        return

    user_id = update.effective_user.id
    remaining = get_remaining(user_id, DAILY_LIMIT)
    if remaining <= 0:
        await update.message.reply_text(
            "استخدامك انتهى لليوم (الحد الأقصى 5 تحميلات). جرّب مرة أخرى غداً."
        )
        return

    status_msg = await update.message.reply_text("جاري جلب بيانات الفيديو...")
    try:
        info = await asyncio.to_thread(get_video_info, text)
    except Exception as exc:
        await status_msg.edit_text(f"تعذر قراءة الرابط: {exc}")
        return

    session_id = uuid.uuid4().hex[:12]
    URL_STORE[session_id] = text

    duration = info["duration"] or 0
    mins, secs = divmod(int(duration), 60)
    caption = (
        f"🎬 *{info['title']}*\n"
        f"⏱ المدة: {mins:02d}:{secs:02d}\n"
        f"📊 المتبقي لك اليوم: {remaining}/{DAILY_LIMIT}\n\n"
        "اختر الصيغة أو الجودة المطلوبة:"
    )

    await status_msg.edit_text(
        caption,
        parse_mode="Markdown",
        reply_markup=build_quality_keyboard(session_id),
    )

async def handle_download_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    try:
        _, session_id, mode = query.data.split("|", 2)
    except ValueError:
        return

    user_id = query.from_user.id
    if get_remaining(user_id, DAILY_LIMIT) <= 0:
        await query.edit_message_text(
            "استخدامك انتهى لليوم (الحد الأقصى 5 تحميلات). جرّب مرة أخرى غداً."
        )
        return

    url = URL_STORE.get(session_id)
    if not url:
        await query.edit_message_text("انتهت صلاحية الجلسة، أرسل الرابط مرة أخرى.")
        return

    await query.edit_message_text("⏳ جاري التحميل والمعالجة... قد يستغرق ذلك لحظات.")

    file_path: Path | None = None
    try:
        file_path = await asyncio.to_thread(download_media, url, mode)
        size_mb = file_path.stat().st_size / (1024 * 1024)

        if size_mb > MAX_FILE_MB:
            await query.edit_message_text(
                f"⚠️ حجم الملف ({size_mb:.1f} MB) يتجاوز حد الرفع المسموح ({MAX_FILE_MB} MB)."
            )
            return

        with file_path.open("rb") as f:
            if mode == "audio":
                await query.message.reply_audio(audio=f, title=file_path.stem)
            else:
                await query.message.reply_video(video=f, supports_streaming=True)

        allowed, remaining_after = consume_quota(user_id, DAILY_LIMIT)
        if not allowed:
            await query.message.reply_text(
                "استخدامك انتهى لليوم (الحد الأقصى 5 تحميلات)."
            )
        else:
            await query.message.reply_text(
                f"✅ تم الإرسال. المتبقي لك اليوم: {remaining_after}/{DAILY_LIMIT}"
            )

        await query.delete_message()
    except Exception as exc:
        await query.edit_message_text(f"❌ حدث خطأ أثناء التحميل: {exc}")
    finally:
        remove_file(file_path)