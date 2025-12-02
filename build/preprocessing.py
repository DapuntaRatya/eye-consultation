import re
from typing import List

from .config import STOPWORDS
from .synonyms import PHRASE_NORMALIZATION_RULES, WORD_SYNONYM_MAP


def normalize_text(text: str) -> str:

    """
    normalisasi teks menjadi bentuk kanonik yang siap di-split:
    - lowercase
    - normalisasi frasa (PHRASE_NORMALIZATION_RULES)
    - buang karakter non-alfanumerik
    - split, mapping sinonim (WORD_SYNONYM_MAP)
    - buang stopword & token terlalu pendek
    return: string berisi token-token dipisah spasi.
    """

    if not text:
        return ""

    #--> 1) lowercase
    t = text.lower()

    #--> 2) normalisasi frasa (multi-kata)
    for src, dst in PHRASE_NORMALIZATION_RULES:
        t = t.replace(src, dst)

    #--> 3) buang karakter yang aneh (biarkan huruf, angka, spasi)
    t = re.sub(r"[^0-9a-zA-ZÀ-ÿ\s]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()

    #--> 4) tokenisasi + mapping sinonim + filter
    tokens: List[str] = []
    for tok in t.split():
        tok = tok.strip()
        if not tok:
            continue

        #--> mapping sinonim per kata
        tok = WORD_SYNONYM_MAP.get(tok, tok)

        #--> filter stopword & token yg sangat pendek
        if tok in STOPWORDS:
            continue
        if len(tok) <= 2:
            continue

        tokens.append(tok)

    return " ".join(tokens)


def tokens_from_text(text: str) -> List[str]:

    """
    helper ambil list token dari teks mentah.
    (normalize, lalu split.)
    """

    norm = normalize_text(text)
    if not norm:
        return []
    return norm.split()