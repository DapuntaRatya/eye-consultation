PHRASE_NORMALIZATION_RULES: list[tuple[str, str]] = [

    #--> amaurosis / kehilangan penglihatan sementara
    ("seperti ada yang menghalangi penglihatan", "penglihatan tertutup tirai"),
    ("seperti ada yang menghalangi", "penglihatan tertutup tirai"),
    ("seperti tirai jendela yang ditutup", "penglihatan tertutup tirai"),
    ("seperti tirai yang ditutup", "penglihatan tertutup tirai"),
    ("ada yang menarik bayangan dari mata", "penglihatan tertutup tirai"),
    ("seperti bayangan menutup mata", "penglihatan tertutup tirai"),

    #--> belekan / discharge
    ("mata belekan", "mata mengeluarkan kotoran kental"),
    ("belekan", "mata mengeluarkan kotoran kental"),

    #--> silau / glare / halo
    ("lingkaran cahaya di sekitar sumber cahaya", "halo cahaya"),
    ("muncul lingkaran cahaya saat melihat sumber cahaya", "halo cahaya"),
    ("melihat lingkaran di sekeliling cahaya", "halo cahaya"),

    #--> buram / kabur
    ("pandangan samar dan berkabut", "penglihatan kabur"),
    ("pandangan kabur seperti berkabut", "penglihatan kabur"),
    ("pandangan menjadi buram", "penglihatan kabur"),
    ("kadang buram", "penglihatan kabur"),
]

WORD_SYNONYM_MAP: dict[str,str] = {

    #--> radang
    "peradangan" : "radang",
    "inflamasi" : "radang",

    #--> merah
    "memerah": "merah",
    "kemerahan": "merah",

    #--> nyeri / sakit
    "sakit": "nyeri",
    "pegal": "nyeri",
    "luka": "nyeri",
    "perih": "nyeri",
    "pedas": "nyeri",

    #--> kabur / buram
    "buram": "kabur",
    "kabut": "kabur",
    "berkabut": "kabur",
    "samar": "kabur",
    "blur": "kabur",
    "tidak jelas": "kabur",
    "terganggu": "kabur",

    #--> silau
    "silau": "glare",

    #--> fotofobia
    "fotofobia": "sensitif_cahaya",
    "sensitif": "sensitif",

    #--> kotoran mata
    "belek": "kotoran_mata",
    "belekan": "kotoran_mata",
    "keringak": "kotoran_mata",
    "kotoran": "kotoran_mata",

    #--> tepi
    "sisi" : "tepi",
    "pinggir" : "tepi",
    "sebelah" : "tepi",

    #--> tutup
    "menutup": "tutup",
    "menutupi": "tutup",
    "tertutup": "tutup",
    "tertutupi": "tutup",
    "terhalangi": "tutup",
    "menghalangi": "tutup",
}