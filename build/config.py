import os

#--> base path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

#--> lokasi dataset & model
DATASET_PATH = os.path.join(BASE_DIR, "dataset", "dataset_nlp.json")
MODEL_PATH   = os.path.join(BASE_DIR, "models", "eye_semantic_model.npz")

#--> Sentence-Transformer yang digunakan
EMBEDDING_MODEL_NAME = "sentence-transformers/distiluse-base-multilingual-cased-v2"

#--> default behaviour inference
TOP_K_DEFAULT = 5
MIN_SCORE_THRESHOLD = 0.10
LANG = "id"

#--> bobot kombinasi skor
#--> - ALPHA_SIMILARITY: bobot cosine similarity (makna)
#--> - BETA_LEXICAL: bobot lexical-IDF (kata kunci)
ALPHA_SIMILARITY = 0.6
BETA_LEXICAL = 0.4

#--> stopword filtering overlap lexical (reasoning & normalisasi)
STOPWORDS: set[str] = {

    #--> kata umum indonesia
    "dan", "yang", "atau", "di", "ke", "pada", "dari", "dengan", "untuk",
    "dalam", "sebagai", "oleh", "karena", "agar", "guna", "bagi",
    "itu", "ini", "tersebut", "sebuah", "suatu",
    "adalah", "ialah", "merupakan",
    "tidak", "bukan",
    "akan", "telah", "sudah", "pernah", "sedang",
    "juga", "sering", "biasanya", "umumnya", "terutama",
    "lebih", "kurang", "sekitar", "hampir",
    "hingga", "sampai",
    "saat", "ketika", "sebelum", "sesudah",
    "misal", "misalnya", "contoh",
    "kondisi", "keadaan", "bagian",
    "seperti", "terasa",

    #--> kata sangat generik di domain ini
    "mata", "penglihatan",
    "satu", "kedua", "salah", "lain", "lainnya",

    #--> inggris
    "the", "and", "or", "of", "to", "in", "on", "at", "is", "are", "was", "were",
    "a", "an", "that", "this", "these", "those",
    "usually", "generally", "often", "commonly",

    #--> kata generik domain medis yang terlalu umum
    "kondisi", "penyakit", "gangguan", "sistem", "lapisan", "bagian",
    "akibat", "disebabkan", "terjadi", "keadaan",
}