"""Text normalization utilities matching the TEST_D evaluation pipeline."""

import re
import unicodedata


def norm(text: str) -> str:
    """Normalize text with Unicode NFC, collapse whitespace runs to a single space, and strip."""
    text = unicodedata.normalize("NFC", str(text))
    return re.sub(r"\s+", " ", text).strip()


def norm_for_comp(text: str) -> str:
    """Normalize text for duplicate/overlap comparison (norm followed by lowercase)."""
    return norm(text).lower()
