from urllib.parse import unquote, urlparse

from fastapi import HTTPException, Header, status
from app.core.config import settings
from app.services.images.exceptions import MegabyteNotLessNull


def mb_to_bytes(mb: float) -> int:
    if mb < 0:
        raise MegabyteNotLessNull()
    return int(mb * 1024 * 1024)


MAX_IDENTIFY_BODY_SIZE = 6 * 1024 * 1024
async def check_content_length(content_length: int | None = Header(default=None)):
    if content_length is not None and content_length > MAX_IDENTIFY_BODY_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Файл слишком большой",
        )

def extract_object_key(url: str) -> str | None:
    if not url:
        return None

    clean_url = url.strip()

    public_base = settings.S3_PUBLIC_BASE_URL.rstrip("/")
    if public_base and clean_url.startswith(f"{public_base}/"):
        key = clean_url[len(public_base) + 1 :]
        return unquote(key.split("?", 1)[0]) or None

    parsed = urlparse(clean_url)
    path = unquote(parsed.path).lstrip("/")
    if not path:
        return None

    bucket_prefix = f"{settings.S3_BUCKET_NAME}/"
    if path.startswith(bucket_prefix):
        path = path[len(bucket_prefix) :]

    return path or None