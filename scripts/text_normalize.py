"""Text normalization & anti-evasion utilities.

Preserves `norm()` and `norm_for_comp()` for 100% compatibility with existing
hashing (`text_hash`) and `model/v1` / `model/v2` evaluation pipelines, while
adding anti-evasion normalization helpers for obfuscated Vietnamese messages.
"""

import re
import unicodedata

# Invisible / zero-width / bidirectional control characters used to break keywords
ZERO_WIDTH_RE = re.compile(
    r"[\u00ad\u034f\u061c\u180e\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]"
)

# Protected URL / domain-like spans so deobfuscation never alters real/spoofed domains
_PROTECTED_URL_RE = re.compile(
    r"(?:(?:h(?:tt|xx)ps?://|www\.)[^\s]+)"
    r"|(?:(?<![\w@])[a-zA-Z0-9][a-zA-Z0-9\-]{1,62}"
    r"(?:(?:\[\.\]|\(\.\)|\{\.\}|\.)[a-zA-Z0-9][a-zA-Z0-9\-]{0,62})*"
    r"(?:\[\.\]|\(\.\)|\{\.\}|\.)"
    r"(?:com\.vn|gov\.vn|edu\.vn|org\.vn|net\.vn|"
    r"com|vn|net|org|gov|edu|top|xyz|vip|cc|click|online|icu|tk|cfd|cyou|"
    r"buzz|shop|club|work|site|me|link|tech|to|io|app|pro|biz|asia|info|co)"
    r"(?:/[^\s]*)?(?![\w]))",
    flags=re.IGNORECASE,
)

# Separated characters using explicit delimiters: O.T.P, o-t-p, v_c_b, C.o.n.g, v*n*e*i*d
_DELIM_SPLIT_FULL_RE = re.compile(
    r"(?<![A-Za-zÀ-ỹ0-9])([A-Za-zÀ-ỹ0-9](?:[.\-_*~|•/\\][A-Za-zÀ-ỹ0-9]){2,})(?![A-Za-zÀ-ỹ0-9])"
)

# 3+ single letters separated by single spaces: "n g a n", "o t p", "v c b"
_SPACE_SPLIT_3PLUS_RE = re.compile(
    r"(?<![A-Za-zÀ-ỹ0-9])([A-Za-zÀ-ỹ](?: [A-Za-zÀ-ỹ]){2,})(?![A-Za-zÀ-ỹ0-9])"
)

# Pure number or number+unit token (exempt from digit->letter leetspeak conversion)
_NUMERIC_UNIT_RE = re.compile(
    r"^\d+(?:[.,]\d+)?(?:k|tr|trieu|ty|d|đ|vnd|usd|gb|mb|kb|phut|gio|h|ngay|thang|nam|%)?$",
    flags=re.IGNORECASE,
)

_LEET_MAP = str.maketrans(
    {
        "0": "o",
        "1": "i",
        "3": "e",
        "4": "a",
        "5": "s",
        "@": "a",
        "$": "s",
        "!": "i",
    }
)


def norm(text: str) -> str:
    """Normalize text with Unicode NFC, collapse whitespace runs to a single space, and strip."""
    text = unicodedata.normalize("NFC", str(text))
    return re.sub(r"\s+", " ", text).strip()


def norm_for_comp(text: str) -> str:
    """Normalize text for duplicate/overlap comparison (norm followed by lowercase)."""
    return norm(text).lower()


def strip_vietnamese_accents(text: str) -> str:
    """Return an ASCII/diacritic-stripped representation preserving base letters and đ -> d."""
    normalized = unicodedata.normalize("NFD", str(text or ""))
    without_marks = "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")
    return unicodedata.normalize("NFC", without_marks.replace("đ", "d").replace("Đ", "D"))


def _has_leading_single_run(segment: str) -> bool:
    return bool(re.match(r"^\s*[A-Za-zÀ-ỹ](?: [A-Za-zÀ-ỹ])+(?=\s|$|[^\wÀ-ỹ])", segment))


def _has_trailing_single_run(segment: str) -> bool:
    return bool(re.search(r"(?:^|\s|[^\wÀ-ỹ])[A-Za-zÀ-ỹ](?: [A-Za-zÀ-ỹ])+\s*$", segment))


def _collapse_spaced_letters(text: str) -> str:
    """Collapse obfuscated letter-by-letter spacing (e.g. 'n g a n   h a n g', 'o t p').

    Handles both multi-word sequences separated by 2+ spaces (preserving word
    boundaries, including 2-letter words like 'b o   c o n g   a n' or 'm a   o t p')
    and inline 3+ single-letter runs ('o t p', 'v c b').
    """
    # Step 1: Across 2+-space boundaries, collapse adjacent 2+-single-letter runs
    # (e.g., "tu b o   c o n g   a n thong bao" -> "tu bo   cong   an thong bao")
    parts = re.split(r"(\s{2,})", text)
    lead_flags = [(i % 2 == 0) and _has_leading_single_run(parts[i]) for i in range(len(parts))]
    trail_flags = [(i % 2 == 0) and _has_trailing_single_run(parts[i]) for i in range(len(parts))]

    for i in range(0, len(parts), 2):
        seg = parts[i]
        # Collapse trailing spaced-letters if the next segment starts with spaced-letters
        if trail_flags[i] and (i + 2 < len(parts) and lead_flags[i + 2]):
            seg = re.sub(
                r"(^|\s|[^\wÀ-ỹ])([A-Za-zÀ-ỹ](?: [A-Za-zÀ-ỹ])+)(\s*)$",
                lambda m: m.group(1) + m.group(2).replace(" ", "") + m.group(3),
                seg,
            )
        # Collapse leading spaced-letters if the previous segment ended with spaced-letters
        if lead_flags[i] and (i >= 2 and trail_flags[i - 2]):
            seg = re.sub(
                r"^(\s*)([A-Za-zÀ-ỹ](?: [A-Za-zÀ-ỹ])+)(?=\s|$|[^\wÀ-ỹ])",
                lambda m: m.group(1) + m.group(2).replace(" ", ""),
                seg,
            )
        parts[i] = seg

    joined = "".join(parts)

    # Step 2: Handle inline 3+ single-letter sequences separated by single spaces
    return _SPACE_SPLIT_3PLUS_RE.sub(lambda m: m.group(1).replace(" ", ""), joined)


def _protect_urls(text: str) -> tuple[str, dict[str, str]]:
    placeholders: dict[str, str] = {}

    def _stash_url(m: re.Match) -> str:
        # Use Private Use Area sentinels so regexes on letters/digits never alter placeholders
        key = f"\ue000{len(placeholders)}\ue001"
        placeholders[key] = m.group(0)
        return key

    return _PROTECTED_URL_RE.sub(_stash_url, text), placeholders


def _restore_urls(text: str, placeholders: dict[str, str]) -> str:
    for key, val in placeholders.items():
        text = text.replace(key, val)
    return text


def deobfuscate_separated_chars(text: str) -> str:
    """Deobfuscate separated characters (O.T.P, o-t-p, v_c_b, n g a n   h a n g)
    while keeping URLs and domain names intact for downstream extraction.
    """
    raw = ZERO_WIDTH_RE.sub("", unicodedata.normalize("NFC", str(text or "")))
    masked, placeholders = _protect_urls(raw)

    # Collapse delimiter-separated single characters (at least one alphabetic char so
    # phone numbers or dates like 1.2.3 / 10-12-2026 are not merged)
    def _join_delim(m: re.Match) -> str:
        token = m.group(1)
        chars = re.split(r"[.\-_*~|•/\\]", token)
        if any(ch.isalpha() for ch in chars):
            return "".join(chars)
        return token

    step1 = _DELIM_SPLIT_FULL_RE.sub(_join_delim, masked)
    step2 = _collapse_spaced_letters(step1)
    return _restore_urls(step2, placeholders)


def _normalize_leetspeak_tokens(text: str) -> str:
    """Apply leetspeak mapping only to letter-bearing non-URL tokens (e.g. 0tp -> otp,
    v1etcombank -> vietcombank, kh0a -> khoa) while preserving pure numbers, trailing
    exclamation marks, and URLs.
    """
    masked, placeholders = _protect_urls(text)

    def _fix_token(m: re.Match) -> str:
        tok = m.group(0)
        if _NUMERIC_UNIT_RE.match(tok):
            return tok
        # Preserve trailing exclamation punctuation (e.g. "ngay!" should NOT become "ngayi")
        core = tok.rstrip("!")
        trailing_bangs = tok[len(core):]
        if not core or _NUMERIC_UNIT_RE.match(core):
            return tok
        if any(ch.isalpha() for ch in core):
            return core.translate(_LEET_MAP) + trailing_bangs
        return tok

    out = re.sub(r"[A-Za-zÀ-ỹ0-9@$!]+", _fix_token, masked)
    return _restore_urls(out, placeholders)


def normalize_anti_evasion(text: str) -> dict:
    """Build parallel normalized forms for anti-evasion rule & ML analysis.

    Returns a dict with:
      - `raw`: original string
      - `nfc`: Unicode NFC with zero-width characters removed and spaces collapsed
      - `deobfuscated`: NFC with separated characters merged (URLs preserved)
      - `clean`: lowercase, leetspeak-normalized, punctuation-cleaned Vietnamese text
      - `ascii`: diacritic-stripped parallel form of `clean` (không dấu)
      - `evasion_detected`: True when zero-width, char-splitting, or leetspeak obfuscation was observed
    """
    raw = str(text or "")
    nfc_raw = unicodedata.normalize("NFC", raw)
    no_zw = ZERO_WIDTH_RE.sub("", nfc_raw)
    had_zero_width = no_zw != nfc_raw

    deobf_raw = deobfuscate_separated_chars(no_zw)
    had_char_split = re.sub(r"\s+", " ", deobf_raw).strip().lower() != re.sub(r"\s+", " ", no_zw).strip().lower()

    leet_fixed = _normalize_leetspeak_tokens(deobf_raw)
    had_leetspeak = leet_fixed.lower() != deobf_raw.lower()

    clean = leet_fixed.lower()
    clean = re.sub(r"[^a-zA-ZÀ-ỹ0-9\s.:/\-]", " ", clean)
    clean = re.sub(r"\s+", " ", clean).strip()

    ascii_text = strip_vietnamese_accents(clean)
    ascii_text = re.sub(r"\s+", " ", ascii_text).strip()

    return {
        "raw": raw,
        "nfc": re.sub(r"\s+", " ", no_zw).strip(),
        "deobfuscated": re.sub(r"\s+", " ", deobf_raw).strip(),
        "clean": clean,
        "ascii": ascii_text,
        "evasion_detected": bool(had_zero_width or had_char_split or had_leetspeak),
    }
