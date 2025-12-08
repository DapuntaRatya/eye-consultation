import os
os.environ["TRANSFORMERS_NO_TF"] = "1"

from build.engine import EyeSemanticEngine
from build.dialog import DialogState
from build.config import MAX_DIALOG_QUESTIONS, SYMPTOM_DEF

def explain_top_disease(engine: EyeSemanticEngine, state: DialogState, top_idx: int, top_score: float):
    """
    Bangun penjelasan kenapa penyakit ini dipilih:
    - gejala yang mendukung (user jawab 'iya' dan bobotnya besar di penyakit ini)
    - gejala penting yang user jawab 'tidak' (kontraindikasi)
    - cuplikan profil penyakit
    """
    name = engine.names[top_idx]
    did  = engine.ids[top_idx]

    # --- kumpulkan gejala yang dijawab user ---
    supports = []       # list[(key, label, ans, weight, question)]
    contradictions = [] # sama, tapi ans == "tidak"

    for key, ans in state.answers.items():
        if key not in SYMPTOM_DEF:
            continue
        if key not in engine.symptom_keys:
            continue

        s_idx = engine.symptom_keys.index(key)
        w = float(engine.symptom_matrix[top_idx, s_idx])
        if w <= 0.0:
            # gejala itu tidak relevan untuk penyakit ini
            continue

        label = key.replace("_", " ")
        q     = SYMPTOM_DEF[key]["question"]

        if ans == "iya":
            supports.append((key, label, ans, w, q))
        elif ans == "tidak":
            contradictions.append((key, label, ans, w, q))

    # urutkan gejala pendukung & kontraindikasi berdasarkan bobot
    supports.sort(key=lambda x: x[3], reverse=True)
    contradictions.sort(key=lambda x: x[3], reverse=True)

    # --- cuplikan profil penyakit ---
    doc = str(engine.docs[top_idx]) if engine.docs is not None else ""
    words = doc.split()
    snippet = " ".join(words[:40]) + ("..." if len(words) > 40 else "")

    print("\n=== Ringkasan Akhir ===")
    print(
        f"Sistem: Berdasarkan keluhan awal dan jawabanmu, "
        f"kemungkinan terbesar saat ini adalah {name} (ID {did}), "
        f"dengan skor akhir = {top_score:.3f}."
    )

    if supports:
        print("\nBeberapa gejala yang paling mendukung pilihan ini:")
        for key, label, ans, w, q in supports[:5]:
            print(f"  - {label} (kamu menjawab: {ans}, bobot gejala ≈ {w:.2f})")
    else:
        print("\nSaya tidak menemukan gejala spesifik yang sangat kuat mendukung penyakit ini dari jawabanmu.")

    if contradictions:
        print("\nAda juga gejala penting untuk penyakit ini yang kamu jawab TIDAK (kontraindikasi):")
        for key, label, ans, w, q in contradictions[:5]:
            print(f"  - {label} (kamu menjawab: {ans}, seharusnya sering muncul di penyakit ini, bobot ≈ {w:.2f})")

    print("\nCuplikan profil penyakit (gabungan deskripsi + gejala di basis pengetahuan):")
    print(f"  {snippet}")

    print(
        "\nCatatan: ini hanyalah sistem pendukung keputusan berbasis teks, "
        "bukan diagnosis medis pasti. Konsultasi ke dokter mata tetap diperlukan."
    )

def main():
    engine = EyeSemanticEngine()

    print("=== Demo Chatbot Gejala Mata (NLP + Dialog) ===")

    try:
        keluhan = input("\nSistem: Halo, silakan jelaskan keluhanmu.\nUser  : ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nKeluar.")
        return

    if not keluhan:
        print("Sistem: Keluhan kosong, saya tidak bisa memulai konsultasi.")
        return

    # DialogState sekarang langsung:
    # - hitung base_scores dari keluhan awal
    # - infer gejala yang sudah disebut ("merah", "gatal", "berair", dst) sebagai 'iya'
    state = DialogState(engine, keluhan_awal=keluhan)

    print("\n[Sistem] Perkiraan awal berdasarkan keluhan yang kamu sebutkan:")
    initial_rank = state.current_ranking(top_k=3)
    for idx, score in initial_rank:
        print(f"  - {engine.ids[idx]} | {engine.names[idx]} (skor = {score:.3f})")

    # Loop tanya-jawab gejala
    while True:
        symptom_key = state.get_next_symptom()
        if symptom_key is None:
            print("\n[Sistem] Tidak ada pertanyaan gejala lain yang cukup relevan.")
            break

        question = state.format_question(symptom_key)

        try:
            raw = input(f"\nSistem: {question}\nUser  : ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSistem: Konsultasi dihentikan.")
            break

        norm = state.normalize_answer(raw)
        if norm is None:
            print("Sistem: Maaf, saya hanya memahami jawaban ya/tidak.")
            continue

        state.apply_answer(symptom_key, norm)
        state.num_questions += 1

        ranking = state.current_ranking(top_k=3)
        print("\n[Sistem] Perkiraan sementara:")
        for idx, score in ranking:
            print(f"  - {engine.ids[idx]} | {engine.names[idx]} (skor = {score:.3f})")

        if MAX_DIALOG_QUESTIONS is not None and state.num_questions >= MAX_DIALOG_QUESTIONS:
            print("\n[Sistem] Saya sudah menanyakan cukup banyak gejala.")
            break

    # Ringkasan akhir + penjelasan
    final_rank = state.current_ranking(top_k=1)
    if final_rank:
        top_idx, top_score = final_rank[0]
        explain_top_disease(engine, state, top_idx, top_score)
    else:
        print("\nSistem: Saya belum bisa mengerucutkan penyakit dari jawaban ini.")

if __name__ == "__main__":
    main()