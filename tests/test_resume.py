import pytest
from backend.services.resume import validate_pdf, extract_text, mask_contact_details


def test_valid_pdf():
    pdf = b"%PDF-1.4\n" + b"x" * 1000
    with pytest.raises(ValueError) as exc:
        validate_pdf(pdf)
    assert str(exc.value) in ("CORRUPT_PDF", "SCANNED_PDF")


def test_not_pdf():
    with pytest.raises(ValueError) as exc:
        validate_pdf(b"hello")
    assert str(exc.value) == "NOT_PDF"


def test_too_large():
    with pytest.raises(ValueError) as exc:
        validate_pdf(b"%PDF-" + b"x" * (5 * 1024 * 1024))
    assert str(exc.value) == "FILE_TOO_LARGE"


def test_masking():
    text = "Email john@example.com or call 555-123-4567."
    masked = mask_contact_details(text)
    assert "john@example.com" not in masked
    assert "[EMAIL]" in masked
    assert "555-123-4567" not in masked
