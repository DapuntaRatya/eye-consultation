# app.py
import os
os.environ["TRANSFORMERS_NO_TF"] = "1"
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"  # biar log TF nggak berisik

from flask import Flask, render_template, request, jsonify
from build.engine import EyeSemanticEngine
from build.dialogweb import DialogState, explain_top_disease_text
from build.config import MAX_DIALOG_QUESTIONS

app = Flask(__name__)

# ====== LAZY ENGINE (lebih ringan) ======
_engine: EyeSemanticEngine | None = None

def get_engine() -> EyeSemanticEngine:
    """Inisialisasi engine hanya sekali per proses."""
    global _engine
    if _engine is None:
        print("[APP] Inisialisasi EyeSemanticEngine (pertama kali)...")
        _engine = EyeSemanticEngine()
    return _engine


@app.route("/")
def index():
    # Halaman utama konsultasi
    return render_template("consult.html")


@app.route("/api/start", methods=["POST"])
def api_start():
    data = request.get_json(force=True) or {}
    keluhan = (data.get("keluhan") or "").strip()

    if not keluhan:
        return jsonify({"error": "Keluhan kosong"}), 400

    engine = get_engine()

    # Bangun state awal
    state = DialogState(engine, keluhan_awal=keluhan)

    ranking = [
        {
            "id": engine.ids[idx],
            "name": engine.names[idx],
            "score": float(score),
        }
        for idx, score in state.current_ranking(top_k=3)
    ]

    next_key = state.get_next_symptom()
    response = {
        "keluhan": keluhan,
        "ranking": ranking,
        "answers": {},           # belum ada jawaban eksplisit
        "next_symptom_key": next_key,
        "next_question": state.format_question(next_key) if next_key else None,
        "done": next_key is None,
        "final_explanation": None,
    }

    if next_key is None:
        final_rank = state.current_ranking(top_k=1)
        if final_rank:
            top_idx, top_score = final_rank[0]
            response["final_explanation"] = explain_top_disease_text(
                engine, state, top_idx, top_score
            )

    return jsonify(response)


@app.route("/api/answer", methods=["POST"])
def api_answer():
    data = request.get_json(force=True) or {}

    keluhan = (data.get("keluhan") or "").strip()
    answers = data.get("answers") or {}
    last = data.get("last_answer") or {}

    if not keluhan:
        return jsonify({"error": "Keluhan kosong"}), 400

    engine = get_engine()

    # Bangun ulang state dari awal
    state = DialogState(engine, keluhan_awal=keluhan)

    # Apply semua jawaban sebelumnya
    for key, val in answers.items():
        state.apply_answer(key, val)
        state.asked.add(key)
        state.num_questions += 1

    # Apply jawaban terbaru (kalau ada)
    key = last.get("key")
    val = last.get("value")
    if key and val:
        state.apply_answer(key, val)
        state.asked.add(key)
        state.num_questions += 1
        answers[key] = val  # update map

    ranking = [
        {
            "id": engine.ids[idx],
            "name": engine.names[idx],
            "score": float(score),
        }
        for idx, score in state.current_ranking(top_k=3)
    ]

    # Cari pertanyaan berikutnya
    if MAX_DIALOG_QUESTIONS is not None and state.num_questions >= MAX_DIALOG_QUESTIONS:
        next_key = None
    else:
        next_key = state.get_next_symptom()

    done = next_key is None

    result = {
        "keluhan": keluhan,
        "ranking": ranking,
        "answers": answers,
        "next_symptom_key": next_key,
        "next_question": state.format_question(next_key) if next_key else None,
        "done": done,
        "final_explanation": None,
    }

    if done:
        final_rank = state.current_ranking(top_k=1)
        if final_rank:
            top_idx, top_score = final_rank[0]
            result["final_explanation"] = explain_top_disease_text(
                engine, state, top_idx, top_score
            )

    return jsonify(result)


if __name__ == "__main__":
    host = "127.0.0.1"
    port = int(os.environ.get("PORT", 5000))
    debug = True

    print(f"[APP] Server berjalan di http://{host}:{port} (debug={debug}, reloader=False)")
    # Matikan reloader supaya engine tidak ke-load 2x
    app.run(host=host, port=port, debug=debug, use_reloader=False)