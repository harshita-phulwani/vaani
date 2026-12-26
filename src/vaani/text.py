"""Language identification, fuzzy word matching and numbers."""
from __future__ import annotations

import re
import unicodedata

SCRIPTS = {"hi": (0x0900, 0x097F), "bn": (0x0980, 0x09FF), "ta": (0x0B80, 0x0BFF)}
LANGUAGES = ("en", "hi", "hi-Latn", "ta", "bn")
_HINGLISH = set("""hai hain nahi nahin kya mera meri mere mujhe hum aap kaise kahan kab ka ki ke ko se mein karna karo karni kar
chahiye raha rahi ho gaya gayi bijli paani pani sadak kachra shikayat yojana umar saal haan ji bhai kripya batao bataiye aur""".split())
_WORD = re.compile(r"[^\W_]+(?:[\u0900-\u0dff]+)*", re.UNICODE)


def words(text: str) -> list[str]:
    """Words with their vowel signs kept, lower case."""
    out, current = [], ""
    for char in unicodedata.normalize("NFC", text.lower()):
        if char.isalnum() or unicodedata.category(char) in ("Mn", "Mc") or char in "\u200c\u200d":
            current += char
        elif current:
            out.append(current)
            current = ""
    return out + [current] if current else out


def detect(text: str, previous: str | None = None) -> str:
    """The main language of a mixed sentence. Short or neutral turns keep the previous one."""
    counts = {code: sum(lo <= ord(c) <= hi for c in text) for code, (lo, hi) in SCRIPTS.items()}
    best = max(counts, key=counts.get)
    latin = [w for w in words(text) if w.isascii() and w.isalpha()]
    if counts[best] and counts[best] >= 0.3 * sum(len(w) for w in latin):
        return best
    if not latin:
        return previous or "en"
    hinglish = sum(w in _HINGLISH for w in latin)
    if hinglish >= 2 or hinglish / len(latin) >= 0.3:
        return "hi-Latn"
    if previous and previous != "en" and len(latin) <= 2:
        return previous
    return "en"


def distance(a: str, b: str, limit: int) -> int:
    """Edit distance, giving up once it passes ``limit``. A swap of neighbours counts once."""
    if abs(len(a) - len(b)) > limit:
        return limit + 1
    older, row = [], list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        new = [i]
        for j, y in enumerate(b, 1):
            cost = min(row[j] + 1, new[-1] + 1, row[j - 1] + (x != y))
            if i > 1 and j > 1 and x == b[j - 2] and a[i - 2] == y:
                cost = min(cost, older[j - 2] + 1)
            new.append(cost)
        if min(new) > limit:
            return limit + 1
        older, row = row, new
    return row[-1]


def similar(word: str, target: str) -> bool:
    """Forgiving for long words, strict for short ones, where one letter changes the meaning."""
    if word == target:
        return True
    limit = 0 if len(target) < 4 else 1 if len(target) < 7 else 2
    return limit > 0 and word[0] == target[0] and distance(word, target, limit) <= limit


def contains(tokens: list[str], phrase: str, fuzzy: bool = True) -> bool:
    target = words(phrase)
    n = len(target)
    match = similar if fuzzy else str.__eq__
    return any(all(match(tokens[i + k], target[k]) for k in range(n)) for i in range(len(tokens) - n + 1))


_SCALE = {"hundred": 100, "sau": 100, "सौ": 100, "thousand": 1000, "hazar": 1000, "hazaar": 1000, "हजार": 1000, "हज़ार": 1000,
          "ஆயிரம்": 1000, "হাজার": 1000, "lakh": 100_000, "lakhs": 100_000, "लाख": 100_000, "லட்சம்": 100_000, "লাখ": 100_000, "লক্ষ": 100_000}
_COUNT = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
          "ek": 1, "do": 2, "teen": 3, "char": 4, "paanch": 5, "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पांच": 5, "पाँच": 5,
          "ஒரு": 1, "இரண்டு": 2, "மூன்று": 3, "এক": 1, "দুই": 2, "তিন": 3}
_NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")


def numbers(text: str) -> list[float]:
    """Numbers in any supported digits, with Indian multipliers: '2 lakh', 'do lakh', '२ लाख'."""
    text = "".join(str(unicodedata.digit(c)) if c.isdigit() and not c.isascii() else c for c in unicodedata.normalize("NFC", text))
    text = _NUMBER.sub(lambda m: f" {m.group().replace(',', '')} ", text)
    found: list[float] = []
    tokens = text.lower().split()
    for i, token in enumerate(tokens):
        token = token.strip(".,?!।")
        value = float(token) if re.fullmatch(r"\d+(\.\d+)?", token) else None
        following = tokens[i + 1].strip(".,?!।") if i + 1 < len(tokens) else ""
        if value is None and following in _SCALE:
            value = _COUNT.get(token)
        if value is not None:
            found.append(value * _SCALE.get(following, 1))
    return found
