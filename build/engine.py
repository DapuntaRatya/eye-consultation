# build/engine.py
import os
os.environ["TRANSFORMERS_NO_TF"] = "1"

import sys
from typing import Dict, List

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from .config import (
    MODEL_PATH,
    TOP_K_DEFAULT,
    MIN_SCORE_THRESHOLD,
    ALPHA_SIMILARITY,
    BETA_LEXICAL,
    STOPWORDS,
    template_symptom,
    SYMPTOM_DEF,
)
from .preprocessing import normalize_text, tokens_from_text

#--> normalisasi text & ignore stopword
def keyword_overlap(complaint: str, profile_text: str, max_keywords: int = 5):
    c_norm = normalize_text(complaint)
    p_norm = normalize_text(profile_text)

    c_tokens = set(c_norm.split())
    p_tokens = set(p_norm.split())

    overlap = list(c_tokens & p_tokens)
    overlap_filtered = [t for t in overlap if t not in STOPWORDS]

    return overlap_filtered[:max_keywords]


class EyeSemanticEngine:
    def __init__(self, model_path: str = MODEL_PATH):
        data = np.load(model_path, allow_pickle=True)

        self.ids = data["ids"]
        self.names = data["names"]
        self.docs = data["docs"]
        self.token_lists = data["token_lists"]
        self.disease_embeddings = data["disease_embeddings"]
        self.N = int(data["N"][0])

        vocab_tokens = data["vocab_tokens"]
        idf_values = data["idf_values"]

        self.idf_dict: Dict[str, float] = {
            tok: float(w) for tok, w in zip(vocab_tokens, idf_values)
        }

        embedding_model_name = str(data["embedding_model_name"][0])
        self.embedding_model_name = embedding_model_name
        print(f"[ENGINE] Penyakit: {self.N}")
        print(f"[ENGINE] Embedding model: {self.embedding_model_name}")

        self.embedder = SentenceTransformer(self.embedding_model_name)

        # set token disease sebagai set
        self.disease_token_sets: List[set] = [
            set(tokens) for tokens in self.token_lists
        ]

        # ============================================================
        #  SYMPTOM MATRIX: bobot otomatis untuk tiap (penyakit, gejala)
        # ============================================================
        # Urutan kunci gejala yang dipakai engine. Kita pakai template_symptom
        # tapi hanya yang punya definisi di SYMPTOM_DEF.
        self.symptom_keys: List[str] = [
            key for key in template_symptom if key in SYMPTOM_DEF
        ]

        S = len(self.symptom_keys)
        self.symptom_matrix = np.zeros((self.N, S), dtype=float)

        for di, tokens in enumerate(self.token_lists):
            dset = set(tokens)

            for sj, key in enumerate(self.symptom_keys):
                meta = SYMPTOM_DEF[key]
                concept_tokens = set(meta.get("tokens", []))
                if not concept_tokens:
                    continue

                overlap = dset & concept_tokens
                if not overlap:
                    continue

                # bobot = jumlah IDF token konsep yang muncul di penyakit ini
                score = 0.0
                for tok in overlap:
                    score += self.idf_dict.get(tok, 0.0)

                self.symptom_matrix[di, sj] = score

        print(f"[ENGINE] Symptom keys: {len(self.symptom_keys)}")
        # OPTIONAL: cek berapa banyak gejala yang benar-benar muncul
        nonzero_cols = (self.symptom_matrix > 0).any(axis=0).sum()
        print(f"[ENGINE] Symptom columns with any signal: {nonzero_cols}/{S}")

    # --------------------------------------------------------------
    #  Helper: embedding query
    # --------------------------------------------------------------
    def encode_query(self, text: str) -> np.ndarray:
        emb = self.embedder.encode([text])
        return emb[0]

    #--> hitung raw lexical score (IDF-sum overlap) tiap penyakit
    def compute_lexical_raw(self, query_tokens: List[str]) -> List[float]:
        raw_scores: List[float] = []

        qset = set(query_tokens)

        for dset in self.disease_token_sets:
            overlap = qset & dset
            if not overlap:
                raw_scores.append(0.0)
                continue

            s = 0.0
            for tok in overlap:
                s += self.idf_dict.get(tok, 0.0)
            raw_scores.append(s)

        return raw_scores

    # --------------------------------------------------------------
    #  Core scoring: komponen sim, lexical, dan skor final
    # --------------------------------------------------------------
    def _compute_components(self, keluhan: str):
        # embedding query (makna)
        query_emb = self.encode_query(keluhan)
        sims = cosine_similarity(
            query_emb.reshape(1, -1), self.disease_embeddings
        )[0]

        # token query (lexical-IDF)
        query_tokens = tokens_from_text(keluhan)
        lex_raw = self.compute_lexical_raw(query_tokens)

        # normalisasi lexical 0..1
        max_lex = max(lex_raw) if lex_raw else 0.0
        if max_lex <= 0.0:
            lex_norm = [0.0 for _ in lex_raw]
        else:
            lex_norm = [s / max_lex for s in lex_raw]

        scores = []
        for idx in range(self.N):
            sim = float(sims[idx])
            lex = float(lex_norm[idx])
            final_score = ALPHA_SIMILARITY * sim + BETA_LEXICAL * lex
            scores.append(final_score)

        scores = np.array(scores, dtype=float)
        sims = np.array(sims, dtype=float)
        lex_norm = np.array(lex_norm, dtype=float)

        return scores, sims, lex_norm

    # --------------------------------------------------------------
    #  Skor semua penyakit (dipakai DialogState)
    # --------------------------------------------------------------
    def score_all(self, keluhan: str) -> np.ndarray:
        scores, _, _ = self._compute_components(keluhan)
        return scores

    # --------------------------------------------------------------
    #  core search
    # --------------------------------------------------------------
    def search(self, keluhan: str, top_k: int = TOP_K_DEFAULT,
               min_score: float | None = None) -> List[dict]:

        if min_score is None:
            min_score = MIN_SCORE_THRESHOLD

        scores, sims, lex_norm = self._compute_components(keluhan)

        results = []
        for idx in range(self.N):
            final_score = float(scores[idx])
            if final_score < min_score:
                continue

            sim = float(sims[idx])
            lex = float(lex_norm[idx])

            #--> overlap untuk reasoning (pakai normalize_text)
            overlap_raw = keyword_overlap(keluhan, self.docs[idx], max_keywords=50)
            overlap_sorted = sorted(
                set(overlap_raw),
                key=lambda t: self.idf_dict.get(t, 0.0),
                reverse=True,
            )

            results.append(
                {
                    "id": self.ids[idx],
                    "name": self.names[idx],
                    "score": final_score,
                    "similarity": sim,
                    "lexical": lex,
                    "overlap_tokens": overlap_sorted,
                    "doc": self.docs[idx],
                }
            )

        #--> urutkan dari skor tertinggi
        results.sort(key=lambda x: x["score"], reverse=True)

        return results[:top_k]


def pretty_print_result(results: List[dict]):

    if not results:
        print("Tidak ada penyakit yang melewati threshold skor.")
        return

    print("Hasil ranking penyakit:")
    for r in results:
        ov = ", ".join(r["overlap_tokens"]) if r["overlap_tokens"] else "-"
        print(
            f"- {r['id']} | {r['name']}: skor = {r['score']:.3f} | overlap: {ov}"
        )

    top = results[0]
    snippet = " ".join(top["doc"].split()[:40]) + "..."
    print("\nReasoning untuk penyakit teratas:")
    print(f"> Dipilih: {top['id']} | {top['name']}")
    print(f"> Skor: {top['score']:.3f}")
    print(f"> Kata/konsep pendukung (overlap): {', '.join(top['overlap_tokens']) or '-'}")
    print(f"> Cuplikan profil penyakit:\n  {snippet}")


DiseaseSemanticEngine = EyeSemanticEngine

if __name__ == "__main__":
    engine = EyeSemanticEngine()

    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        res = engine.search(query)
        pretty_print_result(res)
    else:
        while True:
            try:
                q = input("\nMasukkan keluhan : ").strip()
            except (EOFError, KeyboardInterrupt):
                break

            if not q:
                break

            res = engine.search(q)
            pretty_print_result(res)