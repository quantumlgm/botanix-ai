from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import telegramify_markdown
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message

from bot.core.config import settings
from bot.core.texts import CARE_DISCLAIMER, PLANTNET_ATTRIBUTION

PLANT_RESULT_LIMIT = 4000
TRUNCATION_NOTICE = "\n\n\\.\\.\\. *Полный текст доступен в приложении*"


def build_web_app_url(chat_id: str | None = None) -> str:
    parts = urlsplit(settings.WEB_APP_URL)
    query = parse_qsl(parts.query, keep_blank_values=True)
    if chat_id:
        query.append(("chat_id", chat_id))
    return urlunsplit(parts._replace(query=urlencode(query)))


async def safe_edit_text(
    callback: CallbackQuery, text: str, reply_markup: InlineKeyboardMarkup | None = None
) -> None:
    if isinstance(callback.message, Message):
        await callback.message.edit_text(text=text, reply_markup=reply_markup)
    elif callback.message:
        await callback.message.answer(text=text, reply_markup=reply_markup)


def build_plant_markdown(result: dict) -> str:
    sci_name = result.get("scientific_name", "Неизвестный вид")
    family = result.get("family_name", "")
    common_names = result.get("common_names", [])
    confidence = result.get("confidence", 0.0) * 100
    raw_reply = result.get("reply", "")

    header_parts = [f"🌿 **{sci_name}**"]
    if common_names:
        header_parts.append(f"*{', '.join(common_names)}*")
    if family:
        header_parts.append(f"🧬 Семейство: {family}")

    header_parts.append(f"🎯 Точность: **{confidence:.0f}%**")

    full_markdown = "\n".join(header_parts) + "\n\n" + raw_reply

    converted = telegramify_markdown.markdownify(full_markdown)
    footer = "\n\n" + telegramify_markdown.markdownify(
        f"_{CARE_DISCLAIMER}_\n_{PLANTNET_ATTRIBUTION}_"
    )

    body_limit = max(0, PLANT_RESULT_LIMIT - len(footer) - len(TRUNCATION_NOTICE))
    if len(converted) > body_limit:
        converted = converted[:body_limit] + TRUNCATION_NOTICE

    return converted + footer
