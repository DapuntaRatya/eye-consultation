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

respon_map = {
    "iya" : "iya",
    "y" : "iya",
    "ya" : "iya",
    "iya" : "iya",
    "iye" : "iya",
    "yes" : "iya",
    "yess": "iya",
    "yaa" : "iya",
    "hooh" : "iya",
    "yoi" : "iya",
    "yo" : "iya",
    "ye" : "iya",
    "yaa": "iya",
    "iyaa": "iya",
    "iyah": "iya",
    "ia": "iya",
    "ok": "iya",
    "oke": "iya",
    "okay": "iya",
    "sip": "iya",
    "siap": "iya",
    "betul": "iya",
    "benar": "iya",
    "bener": "iya",
    "tidak" : "tidak",
    "dak" : "tidak",
    "nggak" : "tidak",
    "ngak" : "tidak",
    "ndak" : "tidak",
    "endak" : "tidak",
    "gak" : "tidak",
    "ga" : "tidak",
    "idak" : "tidak",
    "enda" : "tidak",
    "engga" : "tidak",
    "enga" : "tidak",
    "g" : "tidak",
    "ngga" : "tidak",
    "no": "tidak",
    "nope": "tidak",
    "belum": "tidak",
    "blum": "tidak",
    "blm": "tidak",
    "belom": "tidak",
    "blom": "tidak",
}

# Kunci gejala (konsep) untuk mata / penglihatan
template_symptom = [

    # Permukaan mata
    "merah",                # mata / bagian putih mata merah
    "berair",               # berair / air mata berlebihan
    "kering",               # mata terasa kering
    "gatal",                # rasa gatal
    "nyeri",                # sakit / perih / pedih
    "panas_terbakar",       # rasa panas / terbakar di mata
    "iritasi",              # rasa tidak nyaman / perih ringan

    # Cairan / kotoran / belekan
    "kotoran_mata",         # belek / cairan kental / nanah
    "belekan_berkerak",     # kerak di bulu mata / kelopak saat bangun tidur

    # Bengkak / struktur kelopak
    "bengkak",              # pembengkakan di mata / sekitar mata
    "bengkak_kelopak",      # kelopak bengkak
    "benjolan_kelopak",     # kalazion / benjolan di kelopak mata

    # Sensasi benda asing
    "rasa_mengganjal",      # seperti ada pasir / benda asing
    "rasa_ada_benda_asing", # sensasi foreign body

    # Ketajaman penglihatan
    "penglihatan_kabur",    # kabur / buram / berkabut
    "penglihatan_ganda",    # diplopia
    "penglihatan_tertutup", # seperti tertutup sesuatu / tirai
    "lapang_pandang_menyempit",  # pandangan mengecil dari samping
    "bintik_hitam_tengah",       # noda hitam di tengah penglihatan
    "bintik_mengambang",         # floaters mengambang di lapang pandang

    # Cahaya
    "sensitif_cahaya",      # silau / fotofobia
    "halo_cahaya",          # lingkaran / halo di sekitar cahaya
    "sulit_di_gelap",       # susah melihat di tempat gelap / rabun malam

    # Bentuk & posisi mata
    "selaput_putih_mata",   # pterigium: selaput di putih mata
    "mata_menonjol",        # bola mata menonjol keluar
    "mata_juling",          # tidak sejajar / juling
    "kelopak_turun",        # ptosis / kelopak terkulai
    "pupil_berubah",        # bentuk / ukuran pupil berubah
]

SYMPTOM_DEF = {
    # ========== PERMUKAAN MATA ==========
    "merah": {
        "question": "Apakah mata kamu tampak merah?",
        "tokens": ["merah"],
    },
    "berair": {
        "question": "Apakah mata kamu sering berair atau keluar air mata berlebihan?",
        "tokens": ["berair"],
    },
    "kering": {
        "question": "Apakah mata kamu terasa kering?",
        "tokens": ["kering"],
    },
    "gatal": {
        "question": "Apakah mata kamu terasa gatal?",
        "tokens": ["gatal"],
    },
    "nyeri": {
        "question": "Apakah mata kamu terasa nyeri, sakit, atau perih?",
        "tokens": ["nyeri"],  # 'sakit', 'perih' dll sudah dinormalisasi ke 'nyeri'
    },
    "panas_terbakar": {
        "question": "Apakah mata terasa panas atau seperti terbakar?",
        "tokens": ["panas", "terbakar"],
    },
    "iritasi": {
        "question": "Apakah mata terasa sangat teriritasi atau tidak nyaman?",
        "tokens": ["iritasi"],
    },

    # ========== CAIRAN / KOTORAN ==========
    "kotoran_mata": {
        "question": "Apakah mata kamu mengeluarkan banyak kotoran atau belek?",
        "tokens": ["kotoran_mata"],  # dari WORD_SYNONYM_MAP
    },
    "belekan_berkerak": {
        "question": "Apakah bulu mata atau kelopak tampak berkerak oleh kotoran saat bangun tidur?",
        "tokens": ["kotoran_mata", "berkerak"],
    },

    # ========== BENGKAK / KEL0PAK ==========
    "bengkak": {
        "question": "Apakah area sekitar mata tampak bengkak?",
        "tokens": ["bengkak"],
    },
    "bengkak_kelopak": {
        "question": "Apakah kelopak mata kamu tampak bengkak?",
        "tokens": ["bengkak", "kelopak"],
    },
    "benjolan_kelopak": {
        "question": "Apakah ada benjolan di kelopak mata?",
        "tokens": ["benjolan", "kelopak"],
    },

    # ========== SENSASI BENDA ASING ==========
    "rasa_mengganjal": {
        "question": "Apakah mata terasa seperti ada yang mengganjal atau seperti kemasukan pasir?",
        "tokens": ["mengganjal", "pasir"],
    },
    "rasa_ada_benda_asing": {
        "question": "Apakah kamu merasa seperti ada benda asing di dalam mata?",
        "tokens": ["benda", "asing"],
    },

    # ========== KETAJAMAN / LAPANG PANDANG ==========
    "penglihatan_kabur": {
        "question": "Apakah penglihatanmu terasa kabur atau buram?",
        "tokens": ["kabur"],
    },
    "penglihatan_ganda": {
        "question": "Apakah kamu melihat satu objek menjadi dua (penglihatan ganda)?",
        "tokens": ["ganda"],
    },
    "penglihatan_tertutup": {
        "question": "Apakah penglihatanmu pernah terasa seperti tertutup sesuatu atau tirai?",
        "tokens": ["tertutup", "tirai"],
    },
    "lapang_pandang_menyempit": {
        "question": "Apakah pandanganmu terasa menyempit dari samping (seperti melihat dari terowongan)?",
        "tokens": ["menyempit"],
    },
    "bintik_hitam_tengah": {
        "question": "Apakah kamu melihat bintik hitam di tengah penglihatan?",
        "tokens": ["bintik", "hitam", "tengah"],
    },
    "bintik_mengambang": {
        "question": "Apakah kamu melihat bintik-bintik kecil yang mengambang di lapang pandang (floaters)?",
        "tokens": ["floaters", "mengambang"],
    },

    # ========== CAHAYA ==========
    "sensitif_cahaya": {
        "question": "Apakah kamu mudah silau atau tidak nyaman saat melihat cahaya terang?",
        "tokens": ["sensitif_cahaya", "glare"],  # dari synonym map
    },
    "halo_cahaya": {
        "question": "Apakah kamu melihat lingkaran atau halo di sekitar sumber cahaya?",
        "tokens": ["halo"],
    },
    "sulit_di_gelap": {
        "question": "Apakah kamu kesulitan melihat di tempat gelap atau saat malam hari?",
        "tokens": ["malam", "gelap"],
    },

    # ========== BENTUK & POSISI MATA ==========
    "selaput_putih_mata": {
        "question": "Apakah tampak selaput tumbuh pada bagian putih bola mata?",
        "tokens": ["selaput"],
    },
    "mata_menonjol": {
        "question": "Apakah bola mata tampak menonjol keluar?",
        "tokens": ["menonjol"],
    },
    "mata_juling": {
        "question": "Apakah salah satu mata tampak juling atau tidak sejajar?",
        "tokens": ["juling"],
    },
    "kelopak_turun": {
        "question": "Apakah kelopak mata tampak turun atau terkulai?",
        "tokens": ["terkulai", "turun"],
    },
    "pupil_berubah": {
        "question": "Apakah bentuk atau ukuran pupilmu tampak berubah (misalnya sangat kecil atau tidak bulat)?",
        "tokens": ["pupil", "miosis"],
    },
}

# Seberapa kuat poin dialog gejala memodifikasi skor NLP dasar.
# final_score = base_scores + DIALOG_SYMPTOM_WEIGHT * symptom_scores
DIALOG_SYMPTOM_WEIGHT = 0.5

# Parameter perilaku dialog
TOP_K_DIALOG_CANDIDATES = 3       # fokus dulu ke 3 penyakit teratas
MAX_DIALOG_QUESTIONS    = 10      # maksimum pertanyaan ya/tidak
MIN_SYMPTOM_UTILITY     = 0.20    # gejala terlalu lemah -> tidak usah ditanya
EARLY_STOP_GAP          = 0.75    # kalau #1 jauh di atas #2, boleh berhenti

# ====== Parameter kepercayaan untuk ringkasan akhir ======

# Skor minimal supaya sistem berani bilang
# "kemungkinan terbesar saat ini adalah X"
MIN_FINAL_CONFIDENCE_SCORE = 0.3  # bisa kamu tuning, 0.2–0.3 cukup aman

# Minimal jumlah gejala yang dijawab "iya" untuk penyakit teratas
MIN_POSITIVE_SYMPTOMS_FOR_CONFIDENCE = 3