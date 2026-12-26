import io
import re
from pypdf import PdfReader


EMAIL_RE = re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")
PHONE_RE = re.compile(r"(?:\+?\d[\d\-\s().]{7,}\d)")


def validate_pdf(data: bytes) -> None:
    if len(data) > 5 * 1024 * 1024:
        raise ValueError("FILE_TOO_LARGE")
    if not data.startswith(b"%PDF-"):
        raise ValueError("NOT_PDF")
    try:
        reader = PdfReader(io.BytesIO(data), strict=False)
        if getattr(reader, "is_encrypted", False):
            try:
                if reader.decrypt("") != 1:
                    raise ValueError("PASSWORD_PROTECTED")
            except Exception as exc:
                raise ValueError("PASSWORD_PROTECTED") from exc
        text_parts = []
        if len(reader.pages) > 5:
            raise ValueError("TOO_MANY_PAGES")
        for page in reader.pages:
            text_parts.append(page.extract_text() or "")
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("CORRUPT_PDF") from exc
    text = "\n".join(text_parts).strip()
    if len(text) < 200:
        raise ValueError("SCANNED_PDF")


def extract_text(data: bytes) -> str:
    reader = PdfReader(io.BytesIO(data), strict=False)
    text = "\n".join((page.extract_text() or "") for page in reader.pages)
    text = mask_contact_details(text)
    return text[:12000]


def mask_contact_details(text: str) -> str:
    text = EMAIL_RE.sub("[EMAIL]", text)
    text = PHONE_RE.sub("[PHONE]", text)
    return text
