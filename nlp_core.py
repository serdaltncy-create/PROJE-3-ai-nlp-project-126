import re
from collections import Counter
from typing import Iterable


TR_WORD_RE = re.compile(r"[A-Za-zÇĞİÖŞÜçğıöşü]+(?:['-][A-Za-zÇĞİÖŞÜçğıöşü]+)?")
URL_RE = re.compile(r"https?://[^\s]+", re.IGNORECASE)
EMAIL_RE = re.compile(r"\b[\w.!#$%&'*+/=?^`{|}~-]+@[\w-]+(?:\.[\w-]+)+\b")
NUMBER_RE = re.compile(r"\b\d+(?:[.,]\d+)?\b")

TR_STOPWORDS = {
    "acaba", "ama", "ancak", "bir", "bu", "çok", "da", "de", "diye",
    "daha", "en", "gibi", "hep", "için", "ile", "ise", "kadar", "ki",
    "mi", "mı", "mu", "mü", "ne", "oldu", "olarak", "olan", "ve",
    "veya", "ya", "yani", "var", "yok", "şu", "şey",
}

EN_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for",
    "from", "had", "has", "have", "he", "her", "his", "i", "if", "in",
    "is", "it", "not", "of", "on", "or", "our", "she", "that", "the",
    "their", "they", "this", "to", "was", "we", "with", "you",
}

TR_POSITIVE = {
    "başarılı", "güzel", "harika", "iyi", "kaliteli", "mükemmel",
    "mutlu", "sevinç", "sevindirici", "super", "teşekkür", "tavsiye",
}

TR_NEGATIVE = {
    "berbat", "kötü", "mutsuz", "rezalet", "sinir", "sıkıcı",
    "yetersiz", "üzgün", "zayıf", "korkunç", "problem", "sorun",
}

EN_POSITIVE = {
    "amazing", "awesome", "excellent", "fantastic", "good", "great",
    "happy", "love", "perfect", "recommended", "thank", "wonderful",
}

EN_NEGATIVE = {
    "awful", "bad", "hate", "horrible", "poor", "sad", "terrible",
    "unhappy", "problem", "worst", "disappointed", "boring",
}


def detect_language(text: str) -> str:
    words = TR_WORD_RE.findall(text)
    tr_chars = sum(char in "çğıöşüÇĞİÖŞÜ" for char in text)
    tr_markers = sum(
        1 for word in words
        if word.casefold() in TR_STOPWORDS
    )
    return "Türkçe" if tr_chars > 0 or tr_markers >= 2 else "İngilizce"


def _words(text: str) -> list[str]:
    return [word.casefold() for word in TR_WORD_RE.findall(text)]


def analyze_sentiment(text: str) -> dict:
    language = detect_language(text)
    words = _words(text)
    positive = TR_POSITIVE if language == "Türkçe" else EN_POSITIVE
    negative = TR_NEGATIVE if language == "Türkçe" else EN_NEGATIVE

    pos_count = sum(word in positive for word in words)
    neg_count = sum(word in negative for word in words)
    score = pos_count - neg_count
    total = pos_count + neg_count
    confidence = (abs(score) / total) if total else 0.0

    if score > 0:
        label = "Pozitif"
    elif score < 0:
        label = "Negatif"
    else:
        label = "Nötr"
    return {
        "label": label,
        "score": score,
        "confidence": round(confidence, 3),
        "positive_terms": pos_count,
        "negative_terms": neg_count,
    }


def extract_keywords(text: str, limit: int = 10) -> list[tuple[str, int]]:
    language = detect_language(text)
    stopwords = TR_STOPWORDS if language == "Türkçe" else EN_STOPWORDS
    words = [word for word in _words(text) if len(word) >= 3 and word not in stopwords]
    counts = Counter(words)
    return counts.most_common(max(0, limit))


def extract_entities(text: str) -> dict[str, list[str]]:
    return {
        "E-posta": sorted(set(EMAIL_RE.findall(text))),
        "URL": sorted(set(URL_RE.findall(text))),
        "Sayısal ifade": sorted(set(NUMBER_RE.findall(text))),
    }


def text_statistics(text: str) -> dict:
    words = _words(text)
    sentences = [part for part in re.split(r"[.!?]+", text) if part.strip()]
    return {
        "Karakter": len(text),
        "Kelime": len(words),
        "Cümle": len(sentences),
        "Benzersiz kelime": len(set(words)),
    }


def analyze_text(text: str) -> dict:
    clean_text = text.strip()
    if not clean_text:
        raise ValueError("Metin boş olamaz.")
    sentiment = analyze_sentiment(clean_text)
    return {
        "language": detect_language(clean_text),
        "sentiment": sentiment,
        "keywords": extract_keywords(clean_text),
        "entities": extract_entities(clean_text),
        "statistics": text_statistics(clean_text),
    }


def analyze_batch(texts: Iterable[str]) -> list[dict]:
    results = []
    for index, text in enumerate(texts, start=1):
        clean_text = str(text).strip()
        if not clean_text:
            continue
        result = analyze_text(clean_text)
        result["id"] = index
        result["text"] = clean_text
        results.append(result)
    return results
