# build/dialogweb.py
from __future__ import annotations

from typing import List, Tuple
import numpy as np

from .dialog import DialogState
from .config import (
    SYMPTOM_DEF,
    MIN_FINAL_CONFIDENCE_SCORE,
    MIN_POSITIVE_SYMPTOMS_FOR_CONFIDENCE,
)


def _collect_symptom_evidence(engine, state: DialogState, disease_idx: int
                              ) -> Tuple[List[tuple[str, float]], List[tuple[str, float]]]:
    """
    Ambil daftar gejala yang:
    - mendukung (jawab 'iya' dan bobot gejala > 0 untuk penyakit ini)
    - kontraindikasi (jawab 'tidak' tapi bobot gejala tinggi untuk penyakit ini)
    """
    pos: List[tuple[str, float]] = []
    neg: List[tuple[str, float]] = []

    for key, ans in state.answers.items():
        if key not in SYMPTOM_DEF:
            continue
        if key not in state.engine.symptom_keys:
            continue

        s_idx = state.engine.symptom_keys.index(key)
        w = float(state.engine.symptom_matrix[disease_idx, s_idx])
        if w <= 0:
            continue

        if ans == "iya":
            pos.append((key, w))
        elif ans == "tidak":
            neg.append((key, w))

    # urutkan dari bobot terbesar
    pos.sort(key=lambda x: -x[1])
    neg.sort(key=lambda x: -x[1])
    return pos, neg


def explain_top_disease_text(engine, state: DialogState, top_idx: int, top_score: float) -> str:
    disease_id = engine.ids[top_idx]
    disease_name = engine.names[top_idx]

    scores = state.combined_scores()
    order = np.argsort(-scores)

    # margin antara #1 dan #2 (kalau ada)
    margin = 0.0
    if len(order) > 1:
        margin = float(scores[order[0]] - scores[order[1]])

    pos_list, neg_list = _collect_symptom_evidence(engine, state, top_idx)
    n_pos = len(pos_list)

    # ====== LOGIKA KEPERCAYAAN ======
    # Skenario "ngawur" seperti: keluhan 'test' + semua jawab 'tidak'
    # -> skor kecil/negatif dan n_pos = 0 -> sistem tidak yakin.
    confident = (
        (top_score >= MIN_FINAL_CONFIDENCE_SCORE) and
        (n_pos >= MIN_POSITIVE_SYMPTOMS_FOR_CONFIDENCE)
    )

    lines: List[str] = []

    if not confident:
        # Mode hati-hati: sistem mengakui bahwa dia tidak yakin
        lines.append(
            "Berdasarkan keluhan awal dan jawabanmu, sistem belum menemukan pola gejala "
            "yang cukup kuat untuk menyimpulkan satu penyakit tertentu."
        )
        lines.append(
            f"Secara perhitungan, {disease_name} (ID {disease_id}) memang sedikit lebih mirip "
            f"dibanding penyakit lain, tetapi skor akhirnya relatif rendah ({top_score:.3f}) "
            f"dan hampir tidak didukung oleh gejala yang kamu jawab 'iya'."
        )

        if n_pos > 0:
            lines.append("\nGejala yang sedikit mendukung perhitungan ini:")
            for key, w in pos_list[:3]:
                q = SYMPTOM_DEF[key]["question"]
                jaw = state.answers.get(key, "-")
                lines.append(
                    f"- {q} (kamu menjawab: {jaw}, bobot gejala ≈ {w:.2f})"
                )

        if neg_list:
            lines.append("\nGejala penting yang justru kamu jawab TIDAK:")
            for key, w in neg_list[:3]:
                q = SYMPTOM_DEF[key]["question"]
                lines.append(
                    f"- {q} (kamu menjawab: tidak, bobot gejala ≈ {w:.2f})"
                )

        lines.append(
            "\nDengan kata lain, sistem tidak cukup yakin untuk memberikan dugaan penyakit "
            "yang spesifik. Jika keluhanmu nyata atau mengganggu, sebaiknya periksakan "
            "langsung ke dokter mata."
        )
        lines.append(
            "\nCatatan: ini hanya alat bantu berbasis teks, bukan diagnosis pasti."
        )
        return "\n".join(lines)

    # ====== Mode 'percaya diri' (seperti sebelumnya) ======
    lines.append(
        f"Berdasarkan keluhan awal dan jawabanmu, kemungkinan terbesar saat ini adalah "
        f"{disease_name} (ID {disease_id}) dengan skor akhir {top_score:.3f}."
    )

    if pos_list:
        lines.append("\nGejala yang paling mendukung kemungkinan ini:")
        for key, w in pos_list[:3]:
            q = SYMPTOM_DEF[key]["question"]
            jaw = state.answers.get(key, "-")
            lines.append(
                f"- {q} (kamu menjawab: {jaw}, bobot gejala ≈ {w:.2f})"
            )
    else:
        lines.append(
            "\nBelum ada gejala spesifik yang benar-benar kuat mendukung penyakit ini dari jawabanmu."
        )

    if neg_list:
        lines.append("\nGejala penting yang kamu jawab TIDAK (kontraindikasi):")
        for key, w in neg_list[:3]:
            q = SYMPTOM_DEF[key]["question"]
            lines.append(
                f"- {q} (kamu menjawab: tidak, bobot gejala ≈ {w:.2f})"
            )

    snippet = " ".join(str(engine.docs[top_idx]).split()[:60]) + "..."
    lines.append("\nCuplikan profil penyakit:")
    lines.append(snippet)

    lines.append(
        "\nCatatan: ini hanya alat bantu berbasis teks, bukan diagnosis pasti. "
        "Untuk kepastian, tetap perlu konsultasi dengan dokter mata."
    )

    return "\n".join(lines)


__all__ = ["DialogState", "explain_top_disease_text"]