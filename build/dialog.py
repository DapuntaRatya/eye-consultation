# build/dialog.py
import numpy as np

from .config import (
    respon_map,
    template_symptom,
    SYMPTOM_DEF,
    DIALOG_SYMPTOM_WEIGHT,
    TOP_K_DIALOG_CANDIDATES,
    MAX_DIALOG_QUESTIONS,
    MIN_SYMPTOM_UTILITY,
    EARLY_STOP_GAP,
)
from .engine import EyeSemanticEngine
from .preprocessing import tokens_from_text


class DialogState:
    """
    Menyimpan state percakapan:
    - base_scores: skor awal dari NLP (search) berdasarkan keluhan bebas
    - symptom_scores: akumulasi poin dari jawaban gejala
    - asked: set symptom_key yang sudah ditanya / sudah tersimpulkan dari keluhan awal
    - answers: mapping symptom_key -> "iya"/"tidak"
    """

    def __init__(self, engine: EyeSemanticEngine, keluhan_awal: str | None = None):
        self.engine = engine
        self.asked: set[str] = set()
        self.answers: dict[str, str] = {}
        self.symptom_scores = np.zeros(engine.N, dtype=float)

        # jumlah Q&A eksplisit (tidak termasuk auto-infer dari kalimat awal)
        self.num_questions: int = 0

        self.initial_complaint = keluhan_awal or ""
        if keluhan_awal:
            # skor dasar dari NLP (tanpa dialog)
            self.base_scores = engine.score_all(keluhan_awal)
            # token normalisasi keluhan awal
            self.initial_tokens = tokens_from_text(keluhan_awal)
            # auto-apply gejala yang sudah jelas disebut
            self._bootstrap_from_initial_complaint()
        else:
            self.base_scores = np.zeros(engine.N, dtype=float)
            self.initial_tokens = []

    # ==========================
    #  Bootstrap dari keluhan awal
    # ==========================
    def _bootstrap_from_initial_complaint(self):
        """
        Baca kalimat awal, kalau ada token yang match dengan konsep gejala,
        langsung dianggap jawaban "iya" (tanpa perlu ditanya lagi).
        Contoh: "mata saya merah, sedikit gatal dan berair"
        -> auto 'merah' = iya, 'gatal' = iya, 'berair' = iya.
        """
        if not self.initial_tokens:
            return

        token_set = set(self.initial_tokens)

        for key in self.engine.symptom_keys:
            meta = SYMPTOM_DEF.get(key)
            if not meta:
                continue

            concept_tokens = set(meta.get("tokens", []))
            if not concept_tokens:
                continue

            if token_set & concept_tokens:
                # anggap user sudah mengkonfirmasi gejala ini
                self.apply_answer(key, "iya")
                # (apply_answer akan menambah ke self.asked dan update symptom_scores)

    # ==========================
    #  Normalisasi jawaban user
    # ==========================
    def normalize_answer(self, raw: str) -> str | None:
        if not raw:
            return None
        key = raw.strip().lower()
        return respon_map.get(key)

    # ==========================
    #  Terapkan jawaban pada 1 gejala
    # ==========================
    def apply_answer(self, symptom_key: str, normalized_answer: str):
        if symptom_key not in self.engine.symptom_keys:
            return

        s_idx = self.engine.symptom_keys.index(symptom_key)
        w = self.engine.symptom_matrix[:, s_idx].astype(float)

        max_w = w.max()
        if max_w > 0:
            w = w / max_w  # normalisasi 0..1

        if normalized_answer == "iya":
            delta = w                # point plus
        elif normalized_answer == "tidak":
            delta = -0.5 * w         # point minus (setengah kekuatan)
        else:
            delta = 0.0

        self.symptom_scores += delta
        self.asked.add(symptom_key)
        self.answers[symptom_key] = normalized_answer

    # ==========================
    #  Skor gabungan sekarang
    # ==========================
    def combined_scores(self) -> np.ndarray:
        """
        final_score[d] = base_scores[d] + DIALOG_SYMPTOM_WEIGHT * symptom_scores[d]
        """
        return self.base_scores + DIALOG_SYMPTOM_WEIGHT * self.symptom_scores

    def current_ranking(self, top_k: int | None = None):
        scores = self.combined_scores()
        order = np.argsort(-scores)  # descending
        results: list[tuple[int, float]] = []

        n = len(order) if top_k is None else min(top_k, len(order))
        for i in range(n):
            idx = int(order[i])
            results.append((idx, float(scores[idx])))

        return results

    # ==========================
    #  Pemilihan gejala berikutnya (INTELLIGENT)
    # ==========================
    def get_next_symptom(self) -> str | None:
        """
        Strategi:
        1. Kalau sudah terlalu banyak pertanyaan atau sistem sudah cukup yakin (#1 jauh di atas #2) -> stop.
        2. Ambil TOP_K_DIALOG_CANDIDATES penyakit teratas sebagai fokus.
        3. Untuk setiap gejala yang belum pernah ditanya:
           - lihat bobot gejala itu di penyakit-penyakit fokus
           - hitung utility = rata-rata bobot + 0.5 * (max-min)
           - pilih gejala dengan utility tertinggi
           - kalau utility < MIN_SYMPTOM_UTILITY -> tidak usah ditanya (stop).
        """

        # Batas jumlah pertanyaan
        if MAX_DIALOG_QUESTIONS is not None and self.num_questions >= MAX_DIALOG_QUESTIONS:
            return None

        scores = self.combined_scores()
        if scores.size == 0:
            return None

        order = np.argsort(-scores)

        # Early stop: kalau #1 jauh lebih tinggi dari #2
        if EARLY_STOP_GAP is not None and scores.size >= 2:
            best = float(scores[order[0]])
            second = float(scores[order[1]])
            if (best - second) >= EARLY_STOP_GAP:
                return None

        # Fokus ke beberapa penyakit teratas saja
        k = min(TOP_K_DIALOG_CANDIDATES, len(order))
        cand_idx = order[:k]

        best_key: str | None = None
        best_utility: float = 0.0

        for key in self.engine.symptom_keys:
            if key in self.asked:
                continue
            if key not in SYMPTOM_DEF:
                continue

            s_idx = self.engine.symptom_keys.index(key)
            col = self.engine.symptom_matrix[:, s_idx].astype(float)

            max_global = col.max()
            if max_global <= 0:
                continue

            # norm 0..1 untuk stabil
            col_norm = col / max_global
            top_vals = col_norm[cand_idx]

            if top_vals.max() <= 0:
                continue

            # utility: kombinasi relevansi rata-rata & kemampuan membedakan antar kandidat
            mean_top = float(top_vals.mean())
            spread_top = float(top_vals.max() - top_vals.min())
            utility = mean_top + 0.5 * spread_top

            if utility > best_utility:
                best_utility = utility
                best_key = key

        if best_key is None:
            return None

        if best_utility < MIN_SYMPTOM_UTILITY:
            # semua gejala sisa terlalu lemah / tidak membantu
            return None

        return best_key

    def format_question(self, symptom_key: str) -> str:
        meta = SYMPTOM_DEF.get(symptom_key)
        if not meta:
            return f"Apakah kamu mengalami gejala: {symptom_key.replace('_', ' ')}?"
        return meta["question"]