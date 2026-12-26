# Keyboard mappings registry (strictly no Russian layouts)

UKR_KEYS = (
    "'1234567890-="
    '₴!"№;%:?*()_+'
    "йцукенгшщзхї\\"
    "ЙЦУКЕНГШЩЗХЇ/"
    "фівапролджє"
    "ФІВАПРОЛДЖЄ"
    "ячсмитьбю."
    "ЯЧСМИТЬБЮ,"
)

ENG_KEYS = (
    "`1234567890-="
    '~!@#$%^&*()_+'
    "qwertyuiop[]\\"
    "QWERTYUIOP{}|"
    "asdfghjkl;'"
    'ASDFGHJKL:"'
    "zxcvbnm,./"
    "ZXCVBNM<>?"
)

KEYBOARD_MAPS = {}
LAYOUT_LABELS = {}
FLIP_MODE = {}


def _register_pair(code: str, label: str, src_keys: str, eng_keys: str) -> None:
    to_eng = f"{code}_TO_ENG"
    from_eng = f"ENG_TO_{code}"
    KEYBOARD_MAPS[to_eng] = {"src": src_keys, "target": eng_keys}
    KEYBOARD_MAPS[from_eng] = {"src": eng_keys, "target": src_keys}
    LAYOUT_LABELS[to_eng] = f"{label} -> English"
    LAYOUT_LABELS[from_eng] = f"English -> {label}"
    FLIP_MODE[to_eng] = from_eng
    FLIP_MODE[from_eng] = to_eng


_register_pair("UKR", "Ukrainian", UKR_KEYS, ENG_KEYS)

# Polish (214 QWERTZ)
_register_pair(
    "POL",
    "Polish",
    "yzYZżŻśŚłŁąĄóÓęĘ",
    "zyZY[{]};:'\"\\|/?",
)

# German (QWERTZ)
_register_pair(
    "DEU",
    "German",
    "yzYZßüÜöÖäÄ",
    "zyZY-[{;:'\"",
)

# French (AZERTY)
_register_pair(
    "FRA",
    "French",
    "azqwAZQWmMù%,?;.:/!",
    "qazwQAZW;:'\"mM,<>./",
)

# Spanish (QWERTY)
_register_pair(
    "ESP",
    "Spanish",
    "ñÑçÇ¡¿",
    ";:\\|=+",
)

# Italian (QWERTY)
_register_pair(
    "ITA",
    "Italian",
    "èéòçà°ù§ì",
    "[{;:'\"\\|=",
)

# Portuguese (QWERTY)
_register_pair(
    "POR",
    "Portuguese",
    "çÇºª~^´`",
    ";:'\"\\|[{",
)

# Czech (QWERTZ)
_register_pair(
    "CES",
    "Czech",
    "yzYZ+ěščřžýáíéú)ů\"§!%",
    "zyZY1234567890[]\";:'_",
)

# Slovak (QWERTZ)
_register_pair(
    "SLK",
    "Slovak",
    "yzYZ+ľščťžýáíéúäô§",
    "zyZY1234567890[];'",
)

# Turkish (Q)
_register_pair(
    "TUR",
    "Turkish",
    "ğĞüÜşŞiİöÖçÇ.:",
    "[{]};:'\",<.>/?",
)

# Greek
_register_pair(
    "ELL",
    "Greek",
    ";ςερτυθιοπασδφγηξκλζχψωβνμ:ΣΕΡΤΥΘΙΟΠΑΔΦΓΗΞΚΛΖΧΨΩΒΝΜ",
    "qwertyuiopasdfghjklzxcvbnmQWERTYUIOPADFGHJKLZXCVBNM",
)

# Hebrew (SI-1452)
_register_pair(
    "HEB",
    "Hebrew",
    "/'קראטוןםפשדגכעיחלךף,זסבהנמצתץ.",
    "qwertyuiopasdfghjkl;'zxcvbnm,./",
)

# Arabic (101)
_register_pair(
    "ARA",
    "Arabic",
    "ذضصثقفغعهخحجدشسيبلاتنمكطئءؤرىةوزظ",
    "`qwertyuiop[]asdfghjkl;'zxcvnm,./",
)

# Georgian (QWERTY)
_register_pair(
    "KAT",
    "Georgian",
    "ქწერტყუიოპასდფგჰჯკლზხცვბნმჭღთშჟძჩ",
    "qwertyuiopasdfghjklzxcvbnmWRTSJZC",
)

# Bulgarian (Phonetic)
_register_pair(
    "BUL",
    "Bulgarian",
    "явертъуиопшщюасдфгхйклзьцжбнмчЯВЕРТЪУИОПШЩЮАСДФГХЙКЛЗЬЦЖБНМЧ",
    "qwertyuiop[]\\asdfghjklzxcvbnm`QWERTYUIOP{}|ASDFGHJKLZXCVBNM~",
)

# Hungarian (QWERTZ)
_register_pair(
    "HUN",
    "Hungarian",
    "yzYZőŐúÚéÉáÁűŰöÖüÜóÓ",
    "zyZY[{]};:'\"\\|0)-_=+",
)

# Swedish / Finnish
_register_pair(
    "SWE",
    "Swedish/Finnish",
    "åÅöÖäÄ",
    "[{;:'\"",
)

# Norwegian
_register_pair(
    "NOR",
    "Norwegian",
    "åÅøØæÆ",
    "[{;:'\"",
)

# Danish
_register_pair(
    "DAN",
    "Danish",
    "åÅæÆøØ",
    "[{;:'\"",
)
