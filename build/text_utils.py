import re
from typing import List

from .config import STOPWORDS
from .synonyms import PHRASE_NORMALIZATION_RULES, WORD_SYNONYM_MAP

#--> terapkan normalisasi frasa (multi-kata) sebelum tokenisasi & semua dalam lowercase
def normalize_phrases(text: str) -> str:
    t = text.lower()
    for src, dst in PHRASE_NORMALIZATION_RULES:
        t = t.replace(src, dst)
    return t

#--> buang karakter non-huruf/angka dasar
def clean_text(text: str) -> str:
    t = re.sub(r"[^0-9a-zA-ZÀ-ÿ\s]", " ", text)
    t = re.sub(r"\s+", " ", t).strip()
    return t

def tokenize_and_normalize(text: str) -> List[str]:
    """
    - lowercase
    - normalisasi frasa (PHRASE_NORMALIZATION_RULES)
    - buang karakter aneh
    - tokenisasi by spasi
    - normalisasi kata (WORD_SYNONYM_MAP)
    - buang stopword & token pendek
    """
    if not text:
        return []

    #--> 1) lower + phrase normalization
    t = normalize_phrases(text)

    #--> 2) cleaning
    t = clean_text(t)

    #--> 3) split
    raw_tokens = t.split()

    tokens: List[str] = []
    for tok in raw_tokens:
        tok = tok.strip()
        if not tok:
            continue

        #--> normalisasi kata (sinonim)
        tok = WORD_SYNONYM_MAP.get(tok, tok)

        #--> buang stopword dan token terlalu pendek
        if tok in STOPWORDS:
            continue
        if len(tok) <= 2:
            continue

        tokens.append(tok)

    return tokens

#--> gabung semua field relevan jadi satu dokumen teks untuk di-embedding & di-tokenisasi
def build_disease_document(entry: dict) -> str:

    parts = []

    name = entry.get("name") or ""
    if isinstance(name, list):
        parts.append(" ".join(name))
    else:
        parts.append(str(name))

    aliases = entry.get("aliases") or []
    if isinstance(aliases, list):
        parts.append(" ".join(aliases))
    else:
        parts.append(str(aliases))

    desc = entry.get("description") or ""
    parts.append(str(desc))

    sym = entry.get("symptoms") or ""
    parts.append(str(sym))

    doc = ". ".join(str(p) for p in parts if p)
    return doc