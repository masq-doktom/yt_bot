from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def build_quality_keyboard(session_id: str) -> InlineKeyboardMarkup:
    rows = [
        [
            InlineKeyboardButton("360p MP4", callback_data=f"dl|{session_id}|360"),
            InlineKeyboardButton("720p MP4", callback_data=f"dl|{session_id}|720"),
        ],
        [
            InlineKeyboardButton("1080p MP4", callback_data=f"dl|{session_id}|1080"),
            InlineKeyboardButton("صوت فقط MP3", callback_data=f"dl|{session_id}|audio"),
        ],
    ]
    return InlineKeyboardMarkup(rows)