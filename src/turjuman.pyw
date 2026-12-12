# -*- coding: utf-8 -*-
"""
Turjuman (ترجمان) - live on-screen translator, English -> Arabic. Fully offline.
https://github.com/abuuoof/turjuman
- Reads the whole screen (or a region you drag once).
- Each English text block gets its Arabic translation placed right next to it.
- The overlay is click-through: you can click the game/app behind it normally.
- A small floating button: left click = start/stop, right click = settings menu.
Hotkeys: Ctrl+Shift+T start/stop, Ctrl+Shift+H hide/show, Ctrl+Shift+R select region.
Nothing is saved except your settings; screenshots live in memory only.
"""
import os, sys, json, threading, time, traceback, queue, re, subprocess
import ctypes
from ctypes import wintypes

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

APP_NAME = "ترجمان"
APP_ID = "Turjuman"
VERSION = "1.0.1"
RELEASES_API = "https://api.github.com/repos/abuuoof/turjuman/releases/latest"
REPO_URL = "https://github.com/abuuoof/turjuman"

LANG = "ar"                     # interface language: "ar" | "en"
EN = {'ترجمان': 'Turjuman', ' - خطأ': ' - Error', 'تأشير بالماوس': 'Mouse hover', 'أفلام وحوار': 'Movies & dialogue', 'الشاشة كلها': 'Whole screen', '▶  تشغيل': '▶  Start', '⬚  المنطقة': '⬚  Region', '⚙  الإعدادات': '⚙  Settings', '…  يجهّز': '…  Loading', '⏸  إيقاف': '⏸  Stop', 'إخفاء / إظهار الترجمة     Ctrl+Shift+H': 'Hide / show translation     Ctrl+Shift+H', 'خلفية داكنة': 'Dark background', 'شفافة مع إطار للحروف': 'Transparent, outlined letters', 'شفافة بدون إطار': 'Transparent, no outline', 'لون الخلفية الداكنة...': 'Background colour...', 'شكل الترجمة': 'Translation style', 'أبيض': 'White', 'أصفر': 'Yellow', 'أخضر فاتح': 'Light green', 'سماوي': 'Cyan', 'وردي': 'Pink', 'لون آخر...': 'Other colour...', 'لون الخط': 'Text colour', 'تكبير الخط  A+': 'Bigger text  A+', 'تصغير الخط  A-': 'Smaller text  A-', 'حجم الخط': 'Text size', 'جنب النص': 'Beside the text', 'تحت النص': 'Below the text', 'مكان الترجمة (وضع الشاشة كلها)': 'Translation position (whole screen)', 'تحديد منطقة للوضع الحالي...     Ctrl+Shift+R': 'Select region for this mode...     Ctrl+Shift+R', 'وضع الشاشة كلها: كامل الشاشة': 'Whole screen mode: full screen', 'وضع الأفلام: الشريط الافتراضي أسفل الشاشة': 'Movies mode: default bottom band', 'المناطق': 'Regions', 'دقيقة (أخطاء أقل)': 'Strict (fewer mistakes)', 'عادية': 'Normal', 'متساهلة (تلقط نص أكثر)': 'Loose (catches more text)', 'حساسية القراءة': 'Reading sensitivity', 'دقيق: NLLB (ترجمة أطبع)': 'Accurate: NLLB', 'سريع: Argos (أخف)': 'Fast: Argos', 'محرّك الترجمة': 'Translation engine', 'تعديل قاموس المصطلحات': 'Edit the glossary', 'تحديث القاموس بعد التعديل': 'Reload the glossary', 'طريقة الاستخدام': 'How to use', 'حول ترجمان': 'About Turjuman', 'خروج': 'Exit', 'اسحب فوق مكان الترجمة أو صندوق الحوار': 'Drag over the subtitles or dialogue box', 'اسحب فوق المنطقة اللي تبي تترجمها (مثل نافذة اللعبة)': 'Drag over the area to translate (e.g. the game window)', '  —  Esc للإلغاء': '  —  Esc to cancel', 'مرحبًا بك في ترجمان': 'Welcome to Turjuman', 'يترجم أي نص إنجليزي على شاشتك إلى العربي، مباشرة وبدون إنترنت.': 'Translates any English text on your screen into Arabic, live and offline.', 'وقّف الماوس على أي جملة، تطلع ترجمتها جنبها.': 'Rest the mouse on any sentence to see its translation beside it.', 'يترجم الكلام اللي يطلع أسفل الشاشة تلقائيًا، للأفلام والقصص.': 'Automatically translates the subtitles at the bottom of the screen, for movies and stories.', 'يترجم كل النصوص الظاهرة على الشاشة، كل نص في مكانه.': 'Translates every text on the screen, each in its place.', 'اختصارات: Ctrl+Shift+T تشغيل/إيقاف   •   Ctrl+Shift+M تبديل الوضع   •   Ctrl+Shift+H إخفاء   •   Ctrl+Shift+R تحديد منطقة': 'Shortcuts: Ctrl+Shift+T start/stop   •   Ctrl+Shift+M switch mode   •   Ctrl+Shift+H hide   •   Ctrl+Shift+R select region', 'الشريط أعلى الشاشة: اسحبه من النقاط، وكلك يمين عليه للإعدادات.': 'The bar at the top of the screen: drag it by the dots, right-click it for settings.', 'ابدأ': 'Start', 'ترجمان  ': 'Turjuman  ', 'مترجم شاشة مجاني، يشتغل على جهازك بالكامل. ما يرسل أي صورة أو نص لأي مكان.': 'A free screen translator that runs entirely on your PC. It never sends any image or text anywhere.', 'حاليًا: إنجليزي ← عربي. لغات ثانية جاية قريب.': 'Now: English → Arabic. More languages are coming soon.', 'الترجمة: نموذج NLLB-200 من Meta (رخصة CC-BY-NC 4.0، للاستخدام غير التجاري).': "Translation: Meta's NLLB-200 model (CC-BY-NC 4.0, non-commercial use).", 'قراءة النص: Tesseract OCR (رخصة Apache 2.0).': 'Text reading: Tesseract OCR (Apache 2.0).', 'صفحة البرنامج على GitHub': 'Turjuman on GitHub', 'إغلاق': 'Close', 'يجهّز المترجم...': 'Loading...', 'جاهز': 'Ready', 'ث': 's', 'اللغة / Language': 'Language / اللغة', 'نماذج الترجمة...': 'Translation models...', 'نماذج الترجمة': 'Translation models', 'النموذج القياسي (600M)': 'Standard model (600M)', 'نموذج أقوى (1.3B)': 'Stronger model (1.3B)', 'النموذج الأقوى (3.3B)': 'Strongest model (3.3B)', 'مضمّن مع البرنامج. سريع ودقيق، يناسب أغلب الأجهزة.': 'Included. Fast and accurate, fits most PCs.', 'ترجمة أدق وأطبع. يحتاج 4 GB ذاكرة أو أكثر، وأبطأ شوي.': 'More accurate, more natural. Needs 4 GB RAM or more, a bit slower.', 'أعلى دقة. يحتاج 8 GB ذاكرة أو أكثر، وأبطأ بوضوح.': 'Highest accuracy. Needs 8 GB RAM or more, noticeably slower.', 'مفعّل': 'Active', 'تفعيل': 'Use', 'تحميل': 'Download', 'إلغاء': 'Cancel', 'صفحة النموذج': 'Model page', 'الحجم': 'Size', 'مضمّن': 'included', 'ذاكرة جهازك': "Your PC's memory", 'تنبيه: ذاكرة جهازك أقل من المطلوب لهذا النموذج.': 'Warning: your PC has less memory than this model needs.', 'التحميل من الموقع الأصلي (Hugging Face) مرة وحدة، وبعدها يشتغل بدون إنترنت.': 'Downloaded once from the original source (Hugging Face), then it works offline.', 'يحمّل': 'Downloading', 'فشل التحميل. تأكد من الإنترنت وجرّب مرة ثانية.': 'Download failed. Check your internet and try again.', 'ترجمان شغّال من قبل. شوف شريطه أعلى الشاشة.': 'Turjuman is already running. Look for its bar at the top of the screen.'}

EN.update({'التحقق من التحديثات': 'Check for updates', 'فحص التحديثات تلقائيًا': 'Check for updates automatically', 'يتوفر تحديث جديد': 'A new update is available', 'الإصدار': 'Version', 'نسختك الحالية': 'your version', 'وش الجديد:': "What's new:", 'حدّث الحين': 'Update now', 'لاحقًا': 'Later', 'صفحة الإصدار': 'Release page', 'عندك آخر نسخة من ترجمان.': 'You have the latest version of Turjuman.', 'ما قدرت أتحقق من التحديثات. تأكد من الإنترنت.': "Couldn't check for updates. Check your internet.", 'يحمّل التحديث': 'Downloading the update', 'فشل تحميل التحديث.': 'The update download failed.', 'يثبّت التحديث، وترجمان بيفتح من جديد لحاله...': 'Installing the update; Turjuman will reopen by itself...'})


def t(s):
    """Interface text in the chosen language (the source strings are Arabic)."""
    return EN.get(s, s) if LANG == "en" else s

if getattr(sys, "frozen", False):
    ROOT = os.path.dirname(sys.executable)
else:
    ROOT = os.path.dirname(os.path.abspath(__file__))
# resources (model, OCR engine, icon, glossary) sit next to the exe, or one folder up when run from source
RES = next((d for d in (ROOT, os.path.dirname(ROOT)) if os.path.isdir(os.path.join(d, "nllb"))), ROOT)
ASSETS = os.path.join(RES, "assets")
ICON = os.path.join(ASSETS, "icon.ico")
TESS_EXE = os.path.join(RES, "tesseract", "tesseract.exe")
if not os.path.isfile(TESS_EXE):
    TESS_EXE = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
DATA = os.path.join(os.environ.get("APPDATA") or ROOT, APP_ID)
# portable mode (e.g. inside Windows Sandbox's shared folder): an empty file named "portable" next to the exe
PORTABLE = os.path.isfile(os.path.join(ROOT, "portable"))
if PORTABLE:
    DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)
CFG = os.path.join(DATA, "settings.json")
GLOSS_PATH = os.path.join(DATA, "glossary.json")
if not os.path.isfile(GLOSS_PATH):
    try:
        import shutil
        shutil.copyfile(os.path.join(ASSETS, "glossary.json"), GLOSS_PATH)
    except Exception:
        pass

# only one copy at a time
_MUTEX = ctypes.windll.kernel32.CreateMutexW(None, False, "Local\\TurjumanSingleInstance")
if ctypes.windll.kernel32.GetLastError() == 183:
    ctypes.windll.user32.MessageBoxW(None, "ترجمان شغّال من قبل. شوف شريطه أعلى الشاشة.\n"
                                     "Turjuman is already running.", APP_NAME, 0x40)
    sys.exit(0)

import tkinter as tk
from tkinter import font as tkfont
from tkinter import colorchooser


def _fatal(msg):
    r = tk.Tk(); r.title(t(APP_NAME) + t(" - خطأ")); r.configure(bg="#1e1e1e")
    t = tk.Text(r, bg="#1e1e1e", fg="#ff6b6b", wrap="word", width=90, height=20)
    t.pack(padx=10, pady=10); t.insert("1.0", msg); r.mainloop(); sys.exit(1)


try:
    import numpy as np
    from PIL import Image, ImageOps
    import mss
    import pytesseract
    pytesseract.pytesseract.tesseract_cmd = TESS_EXE
except Exception:
    _fatal("ملفات البرنامج ناقصة. أعد تثبيت ترجمان.\nSome program files are missing. Please reinstall Turjuman.\n\n"
           + traceback.format_exc())
try:
    import argostranslate.translate as atrans
    ARGOS_OK = True
except Exception:
    atrans, ARGOS_OK = None, False

# ------------------------------------------------------------------ Win32
user32 = ctypes.windll.user32
user32.GetWindowLongW.restype = ctypes.c_long
user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
user32.SetWindowLongW.restype = ctypes.c_long
user32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
user32.GetAncestor.restype = wintypes.HWND
user32.GetAncestor.argtypes = [wintypes.HWND, ctypes.c_uint]
user32.SetWindowDisplayAffinity.restype = wintypes.BOOL
user32.SetWindowDisplayAffinity.argtypes = [wintypes.HWND, wintypes.DWORD]
user32.SetWindowPos.restype = wintypes.BOOL
user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
                                ctypes.c_int, ctypes.c_int, ctypes.c_uint]
user32.SetLayeredWindowAttributes.restype = wintypes.BOOL
user32.SetLayeredWindowAttributes.argtypes = [wintypes.HWND, wintypes.DWORD, ctypes.c_ubyte, wintypes.DWORD]
user32.GetAsyncKeyState.restype = ctypes.c_short

GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000
WDA_EXCLUDEFROMCAPTURE = 0x11
HWND_TOPMOST = ctypes.c_void_p(-1)
LWA_COLORKEY, LWA_ALPHA = 0x1, 0x2
KEY = "#010203"                 # transparent color key of the overlay
KEYREF = 0x00030201             # same color as COLORREF (0x00BBGGRR)


def top_hwnd(w):
    w.update_idletasks()
    return user32.GetAncestor(w.winfo_id(), 2) or w.winfo_id()


def set_exstyle(w, add=0, remove=0):
    h = top_hwnd(w)
    ex = user32.GetWindowLongW(h, GWL_EXSTYLE)
    user32.SetWindowLongW(h, GWL_EXSTYLE, (ex | add) & ~remove)
    return h


def exclude_from_capture(w):
    try:
        return bool(user32.SetWindowDisplayAffinity(top_hwnd(w), WDA_EXCLUDEFROMCAPTURE))
    except Exception:
        return False


# ------------------------------------------------------------------ settings
DEFAULTS = {
    "text_color": "#ffffff",
    "label_bg": "#101010",
    "label_bg_on": True,
    "style": "box",              # "box" | "outline" | "plain"
    "mode": "hover",             # "hover" = text under the mouse, "subs" = movies/dialogue band, "auto" = whole screen
    "engine": "auto",            # "auto" | "nllb" (accurate) | "argos" (fast)
    "font_size": 18,
    "position": "beside",        # "beside" | "below"
    "region": None,              # None = whole screen
    "min_conf": 55,
    "handle": [20, 20],
    "scan_interval": 0.35,
    "subs_region": None,         # None = bottom band of the screen
    "toolbar_pos": None,
    "toolbar_collapsed": False,
    "welcome_shown": False,
    "lang": "ar",                # interface language
    "model": "base",             # "base" (bundled 600M) | "nllb13" | "nllb33" (downloaded)
    "auto_update": True,         # check GitHub for a newer version once a day
    "last_update_check": 0,
}


def load_cfg(path):
    c = json.loads(json.dumps(DEFAULTS))
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        for k in DEFAULTS:
            if k in data:
                c[k] = data[k]
        if "style" not in data and data.get("label_bg_on") is False:
            c["style"] = "outline"
    except Exception:
        pass
    if c.get("style") not in ("box", "outline", "plain"):
        c["style"] = "box"
    if c.get("mode") not in ("auto", "hover", "subs"):
        c["mode"] = "hover"
    if c.get("engine") not in ("auto", "nllb", "argos"):
        c["engine"] = "auto"
    try:
        c["font_size"] = max(9, min(40, int(c["font_size"])))
    except Exception:
        c["font_size"] = DEFAULTS["font_size"]
    return c


def save_cfg(c, path):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(c, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


# ------------------------------------------------------------------ translation
def get_translator():
    if not ARGOS_OK:
        raise RuntimeError("argos not installed")
    langs = atrans.get_installed_languages()
    en = next((l for l in langs if l.code == "en"), None)
    ar = next((l for l in langs if l.code == "ar"), None)
    if not en or not ar:
        raise RuntimeError("argos en->ar model not installed")
    return en.get_translation(ar)


NLLB_DIR = os.path.join(RES, "nllb")
ENGINE_PREF = "auto"          # "auto" = NLLB when installed, else Argos; or "nllb" / "argos"


class ArgosEngine:
    """Small, fast model (~90 MB)."""
    name = "argos"

    def __init__(self):
        self.tr = get_translator()

    def translate_batch(self, texts):
        out = []
        for t in texts:
            r = self.tr.translate(t)
            # the model often echoes short Capitalized words back as if they were names
            if norm(r) == norm(t) and t != t.lower():
                r = self.tr.translate(t.lower())
            out.append(r)
        return out


class NllbEngine:
    """Meta NLLB-200 600M (int8, ~620 MB): much more natural Arabic, translates a batch at once."""
    name = "nllb"

    def __init__(self, path):
        import ctranslate2
        import sentencepiece as spm
        threads = max(1, min(8, (os.cpu_count() or 4) - 1))
        self.tr = ctranslate2.Translator(path, device="cpu", compute_type="int8", intra_threads=threads)
        spf = os.path.join(path, "sentencepiece.bpe.model")
        if not os.path.isfile(spf):
            spf = os.path.join(NLLB_DIR, "sentencepiece.bpe.model")
        self.sp = spm.SentencePieceProcessor(model_file=spf)
        self.path = path

    def translate_batch(self, texts):
        src = [["eng_Latn"] + self.sp.encode(t, out_type=str) + ["</s>"] for t in texts]
        res = self.tr.translate_batch(src, target_prefix=[["arb_Arab"]] * len(src), beam_size=2,
                                      max_decoding_length=256, repetition_penalty=1.1)
        out = []
        for r in res:
            toks = r.hypotheses[0]
            if toks and toks[0] == "arb_Arab":
                toks = toks[1:]
            out.append(self.sp.decode(toks).strip())
        return out


MODELS_DIR = os.path.join(DATA, "models") if PORTABLE else \
    os.path.join(os.environ.get("LOCALAPPDATA") or DATA, APP_ID, "models")
MODELS = (
    {"id": "base", "name": "النموذج القياسي (600M)", "desc": "مضمّن مع البرنامج. سريع ودقيق، يناسب أغلب الأجهزة.",
     "size": "", "ram": 2, "page": "https://huggingface.co/facebook/nllb-200-distilled-600M", "repo": None},
    {"id": "nllb13", "name": "نموذج أقوى (1.3B)", "desc": "ترجمة أدق وأطبع. يحتاج 4 GB ذاكرة أو أكثر، وأبطأ شوي.",
     "size": "1.4 GB", "ram": 4, "page": "https://huggingface.co/OpenNMT/nllb-200-distilled-1.3B-ct2-int8",
     "repo": "OpenNMT/nllb-200-distilled-1.3B-ct2-int8"},
    {"id": "nllb33", "name": "النموذج الأقوى (3.3B)", "desc": "أعلى دقة. يحتاج 8 GB ذاكرة أو أكثر، وأبطأ بوضوح.",
     "size": "3.4 GB", "ram": 8, "page": "https://huggingface.co/OpenNMT/nllb-200-3.3B-ct2-int8",
     "repo": "OpenNMT/nllb-200-3.3B-ct2-int8"},
)
MODEL_FILES = ("config.json", "model.bin", "shared_vocabulary.json")
MODEL_PREF = "base"


def model_dir(mid):
    return NLLB_DIR if mid == "base" else os.path.join(MODELS_DIR, mid)


def model_ready(mid):
    if mid == "base":
        return nllb_available()
    return all(os.path.isfile(os.path.join(model_dir(mid), f)) for f in MODEL_FILES)


def total_ram_gb():
    class MS(ctypes.Structure):
        _fields_ = [("l", ctypes.c_ulong), ("load", ctypes.c_ulong), ("total", ctypes.c_ulonglong),
                    ("avail", ctypes.c_ulonglong), ("tp", ctypes.c_ulonglong), ("ap", ctypes.c_ulonglong),
                    ("tv", ctypes.c_ulonglong), ("av", ctypes.c_ulonglong), ("ae", ctypes.c_ulonglong)]
    m = MS(); m.l = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.total / 1024 ** 3


def set_model_pref(mid):
    global MODEL_PREF
    MODEL_PREF = mid if any(m["id"] == mid for m in MODELS) else "base"
    _cache.clear()


def nllb_available():
    return all(os.path.exists(os.path.join(NLLB_DIR, f))
               for f in ("model.bin", "config.json", "shared_vocabulary.txt", "sentencepiece.bpe.model"))


ENGINE = None
_engine_lock = threading.Lock()


def get_engine():
    global ENGINE
    want = "nllb" if ENGINE_PREF in ("auto", "nllb") and nllb_available() else "argos"
    path = model_dir(MODEL_PREF) if model_ready(MODEL_PREF) else NLLB_DIR
    with _engine_lock:
        if ENGINE is None or ENGINE.name != want or (want == "nllb" and getattr(ENGINE, "path", None) != path):
            try:
                ENGINE = NllbEngine(path) if want == "nllb" else ArgosEngine()
            except Exception:
                if want == "argos" and nllb_available():
                    ENGINE = NllbEngine(NLLB_DIR)
                elif ARGOS_OK:
                    ENGINE = ArgosEngine()
                else:
                    _fatal("ملف نموذج الترجمة ناقص. أعد تثبيت ترجمان.\n"
                           "The translation model is missing. Please reinstall Turjuman.\n\n" + traceback.format_exc())
            _cache.clear()
    return ENGINE


def set_engine_pref(p):
    global ENGINE_PREF
    ENGINE_PREF = p if p in ("auto", "nllb", "argos") else "auto"
    _cache.clear()


GLOSS = {}
_cache = {}
_tr_lock = threading.Lock()
CAPS_KEEP = re.compile(r"^[A-Z]{1,2}\d*$")      # HP, XP, MP, L2 ... stay as they are


def norm(s):
    return re.sub(r"[^\w' ]+", "", s).strip().lower()


def load_glossary():
    GLOSS.clear(); _cache.clear()
    try:
        with open(GLOSS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        terms = data.get("terms", {}) if isinstance(data, dict) else {}
        for k, v in terms.items():
            if not k.startswith("_"):
                GLOSS[norm(k)] = v
    except Exception:
        pass


load_glossary()


_SENT_SPLIT = re.compile(r"(?<=[.!?\u2026])\s+(?=[\"'\u201c(]?[A-Z0-9])")


def split_sentences(t):
    """'Really? Are you sure?' -> ['Really?', 'Are you sure?'] (each is translated on its own)."""
    parts = [p.strip() for p in _SENT_SPLIT.split(t) if p.strip()]
    return parts or [t]


def translate_many(texts):
    """Translate a list in one go: glossary / cache first, the rest as one batch."""
    eng = get_engine()
    if len(_cache) > 4000:
        _cache.clear()
    out = [""] * len(texts)
    todo, idx = [], []
    for i, text in enumerate(texts):
        t = " ".join(text.split())
        if not t:
            continue
        if t in _cache:
            out[i] = _cache[t]
            continue
        n = norm(t)
        if n in GLOSS:
            out[i] = GLOSS[n]
        elif CAPS_KEEP.match(t):
            out[i] = t
        else:
            todo.append(t); idx.append(i)
            continue
        _cache[t] = out[i]
    if todo:
        pieces, owner = [], []
        for k, t in enumerate(todo):
            for ps in split_sentences(t):
                pieces.append(ps); owner.append(k)
        try:
            with _tr_lock:
                tr_pieces = eng.translate_batch(pieces)
        except Exception:
            tr_pieces = [""] * len(pieces)
        res = [""] * len(todo)
        for k, r in zip(owner, tr_pieces):
            res[k] = (res[k] + " " + r).strip() if r else res[k]
        # completeness check: if the translation is much shorter than the English, the model
        # probably dropped a part ("...very much, you two are so kind" -> only "thank you").
        # Translate the comma-separated parts one by one and keep the longer result.
        for k, t in enumerate(todo):
            r = res[k]
            if len(t.split()) >= 5 and len(r) < 0.45 * len(t) and "," in t:
                parts = [x.strip() for x in t.split(",") if x.strip()]
                try:
                    with _tr_lock:
                        tp = eng.translate_batch(parts)
                    alt = "، ".join(x for x in tp if x)
                    if len(alt) > len(r):
                        res[k] = alt
                except Exception:
                    pass
        for i, t, r in zip(idx, todo, res):
            out[i] = r
            if r:
                _cache[t] = r
    return out


def translate(text):
    return translate_many([text])[0]


# ------------------------------------------------------------------ OCR
def grab(sct, reg):
    shot = sct.grab({"left": int(reg["left"]), "top": int(reg["top"]),
                     "width": int(reg["width"]), "height": int(reg["height"])})
    return Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")


def signature(img):
    return np.asarray(img.convert("L").resize((192, 108), Image.BILINEAR), dtype=np.int16)


def differs(a, b, thr=2.5):
    if a is None or b is None or a.shape != b.shape:
        return True
    return float(np.abs(a - b).mean()) > thr


def valid_text(t):
    s = t.replace(" ", "")
    if not s:
        return False
    letters = sum(ch.isalpha() for ch in s)
    if letters < 2 or letters / len(s) < 0.5:
        return False
    if len(s) > 1 and len(set(s.lower())) <= 1:
        return False
    return True


def _mk_line(ws):
    x2 = max(w[0] + w[2] for w in ws); y2 = max(w[1] + w[3] for w in ws)
    hs = sorted(w[3] for w in ws)
    return {"x": min(w[0] for w in ws), "y": min(w[1] for w in ws), "x2": x2, "y2": y2,
            "h": hs[len(hs) // 2], "text": " ".join(w[4] for w in ws),
            "confs": [w[5] for w in ws]}


def confident(text, confs, strict=True):
    """Reject short OCR noise (bits of artwork read as letters).
    strict=False is used where the user already points at the text (mouse / subtitle band)."""
    letters = sum(ch.isalpha() for ch in text)
    mean = sum(confs) / max(1, len(confs))
    if not strict:
        return mean >= (60 if letters <= 3 else 40)
    if letters <= 3:
        return mean >= 85
    if letters <= 6:
        return mean >= 72
    return mean >= 60


# ---- tiled OCR: a busy game screen confuses the OCR when read in one piece (most dialogue words
# ---- were missed); reading overlapping tiles in parallel finds them all and is ~2x faster.
from concurrent.futures import ThreadPoolExecutor
_OCR_POOL = ThreadPoolExecutor(max_workers=max(2, min(6, (os.cpu_count() or 4) - 1)))


def _tile_boxes(W, H):
    cols, rows = max(1, round(W / 850)), max(1, round(H / 550))
    if cols * rows == 1:
        return [(0, 0, W, H)]
    tw, th = W / cols, H / rows
    ovx, ovy = int(tw * 0.12), int(th * 0.12)
    return [(max(0, int(c * tw) - ovx), max(0, int(r * th) - ovy),
             min(W, int((c + 1) * tw) + ovx), min(H, int((r + 1) * th) + ovy))
            for r in range(rows) for c in range(cols)]


def _ocr_tile(g, box, ox, oy, pre, word_min, scale):
    x0, y0, x1, y1 = box
    t = g.crop(box)
    if scale != 1.0:
        t = t.resize((int(t.width * scale), int(t.height * scale)), Image.BICUBIC)
    cfg = "--oem 1 --psm 11" + ("" if pre == "normal" else " -c tessedit_do_invert=0")
    d = pytesseract.image_to_data(t, lang="eng", config=cfg, output_type=pytesseract.Output.DICT)
    out = []
    for i in range(len(d["text"])):
        raw = (d["text"][i] or "").strip()
        if raw in ("|", "l", "[", "]"):      # OCR often reads the word "I" as a bar
            raw = "I"
        w = raw.strip("|_~`^")
        if not w:
            continue
        try:
            c = float(d["conf"][i])
        except Exception:
            c = -1
        if c < word_min:
            continue
        if len(w) == 1 and w not in "AaI&" and not w.isdigit():
            continue
        if not any(ch.isalnum() for ch in w):
            continue
        out.append((d["left"][i] / scale + x0 + ox, d["top"][i] / scale + y0 + oy,
                    d["width"][i] / scale, d["height"][i] / scale, w, c))
    return out


def _collect_words(g, ox, oy, pre, word_min):
    W, H = g.size
    side = max(W, H)
    boxes = _tile_boxes(W, H)
    if len(boxes) == 1:
        scale = 2.0 if side < 1000 else (1.5 if side < 1700 else 1.25)
    else:
        scale = 1.25
    parts = list(_OCR_POOL.map(lambda b: _ocr_tile(g, b, ox, oy, pre, word_min, scale), boxes))
    return [w for p in parts for w in p]


def _dedupe(words):
    """Words read twice in the overlap between tiles: keep the surer / longer reading."""
    words = sorted(words, key=lambda w: (-round(w[5] / 10), -len(w[4])))
    kept = []
    for w in words:
        a = (w[0], w[1], w[0] + w[2], w[1] + w[3])
        area = max(1.0, w[2] * w[3])
        dup = False
        for k in kept:
            ix = max(0, min(a[2], k[0] + k[2]) - max(a[0], k[0]))
            iy = max(0, min(a[3], k[1] + k[3]) - max(a[1], k[1]))
            if ix * iy > 0.5 * min(area, max(1.0, k[2] * k[3])):
                dup = True
                break
        if not dup:
            kept.append(w)
    return kept


def _group_rows(words):
    """Put words into text lines by where they are on screen (works across tile borders)."""
    rows = []
    for w in sorted(words, key=lambda w: w[1] + w[3] / 2):
        yc, hw = w[1] + w[3] / 2, w[3]
        best, bd = None, None
        for r in rows:
            hs = sorted(r["hs"]); hm = hs[len(hs) // 2]
            d = abs(yc - r["yc"])
            if d < 0.5 * max(hm, hw) and 0.35 <= hw / max(1.0, hm) <= 2.8 and (bd is None or d < bd):
                best, bd = r, d
        if best is None:
            rows.append({"yc": yc, "hs": [hw], "ws": [w]})
        else:
            best["ws"].append(w); best["hs"].append(hw)
            best["yc"] += (yc - best["yc"]) / len(best["ws"])
    return [r["ws"] for r in rows]



def ocr_blocks(img, ox, oy, min_conf, split_gap=1.1, para_gap=0.8, pre="normal", strict=True,
               with_lh=False):
    # pre: "normal" | "white" (keep only bright pixels: white subtitles / outlined game text)
    #      | "dark" (inverted). strict=False relaxes the noise filters.
    # split_gap: horizontal gap (x line height) that starts a new item.
    #   1.1 keeps menu buttons apart (whole-screen mode); hover mode uses a larger value
    #   so a sentence with short words ("I am going up to...") stays in one piece.
    # para_gap: vertical gap (x line height) under which lines join one paragraph.
    """Return [((x, y, w, h), text)] in screen coordinates, one entry per text block."""
    gray = ImageOps.grayscale(img)
    if pre == "white":
        g = gray.point(lambda v: 0 if v > 185 else 255)
    elif pre == "dark":
        g = ImageOps.invert(ImageOps.autocontrast(gray, cutoff=1))
    else:
        g = ImageOps.autocontrast(gray, cutoff=1)
    word_min = min_conf if strict else min(min_conf, 35)
    words = _dedupe(_collect_words(g, ox, oy, pre, word_min))
    lines = {i: ws for i, ws in enumerate(_group_rows(words))}
    L = []
    for ws in lines.values():
        ws.sort(key=lambda a: a[0])
        hs = sorted(w[3] for w in ws)
        line_h = max(hs[len(hs) // 2], hs[-1] * 0.8)    # line height, not one short word's height
        cur = [ws[0]]
        for wd in ws[1:]:
            prev = cur[-1]
            gap = wd[0] - (prev[0] + prev[2])
            # wide gap = separate item (menu bars, UI) -- unless the next word starts in lowercase,
            # which means it continues the same sentence (menu buttons start with a capital)
            continues = wd[4][:1].islower() and gap < 3.0 * line_h
            if gap > split_gap * line_h and not continues:
                L.append(_mk_line(cur)); cur = [wd]
            else:
                cur.append(wd)
        L.append(_mk_line(cur))
    L = [l for l in L if valid_text(l["text"]) and confident(l["text"], l["confs"], strict)]
    L.sort(key=lambda l: (l["y"], l["x"]))

    paras = []
    for l in L:
        for p in paras:
            last = p["lines"][-1]
            vgap = l["y"] - last["y2"]
            hr = l["h"] / max(1.0, last["h"])
            hov = min(l["x2"], p["x2"]) - max(l["x"], p["x"])
            # a line that doesn't end the sentence continues on the next line (speech bubbles wrap
            # with wide line spacing); short menu items (1-3 words) are never joined this way
            wraps = (not last["text"].rstrip().endswith(SENT_END)
                     and (l["text"][:1].islower() or len(last["text"].split()) >= 4))
            limit = max(para_gap, 1.6 if wraps else 0.0) * last["h"]
            if (-0.3 * last["h"] <= vgap <= limit and 0.65 <= hr <= 1.5
                    and (hov > 0 or abs(l["x"] - p["x"]) < 1.5 * last["h"])):
                p["lines"].append(l)
                p["x"] = min(p["x"], l["x"]); p["x2"] = max(p["x2"], l["x2"]); p["y2"] = max(p["y2"], l["y2"])
                break
        else:
            paras.append({"lines": [l], "x": l["x"], "y": l["y"], "x2": l["x2"], "y2": l["y2"]})

    out = []
    for p in paras:
        text = ""
        for ln in p["lines"]:
            if text.endswith("-"):
                text = text[:-1] + ln["text"]
            else:
                text = (text + " " + ln["text"]).strip()
        text = " ".join(text.split())
        if valid_text(text):
            bbox = (p["x"], p["y"], p["x2"] - p["x"], p["y2"] - p["y"])
            if with_lh:
                hs = sorted(ln["h"] for ln in p["lines"])
                confs = [c for ln in p["lines"] for c in ln["confs"]]
                out.append((bbox, text, hs[len(hs) // 2], sum(confs) / max(1, len(confs))))
            else:
                out.append((bbox, text))
    return out


def is_ready_fast(text):
    """True when the translation is already known (cache or glossary), so it can be shown first."""
    t = " ".join(text.split())
    return t in _cache or norm(t) in GLOSS


# ------------------------------------------------------------------ mouse (hover) helpers
def cursor_pos():
    p = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(p))
    return p.x, p.y


def inside(pt, box, margin=0):
    x, y, w, h = box
    return x - margin <= pt[0] <= x + w + margin and y - margin <= pt[1] <= y + h + margin


def hover_region(pt, m, w=100000, h=480):
    # full screen width so long dialogue lines are never cut, a band around the pointer in height
    w, h = min(w, m["width"]), min(h, m["height"])
    left = min(max(m["left"], pt[0] - w // 2), m["left"] + m["width"] - w)
    top = min(max(m["top"], pt[1] - h // 2), m["top"] + m["height"] - h)
    return {"left": left, "top": top, "width": w, "height": h}


def pick_block(blocks, pt, reach=30):
    best, bd = None, None
    for bbox, t in blocks:
        x, y, w, h = bbox
        dx = max(x - pt[0], 0, pt[0] - (x + w))
        dy = max(y - pt[1], 0, pt[1] - (y + h))
        d = (dx * dx + dy * dy) ** 0.5
        if d <= reach and (bd is None or d < bd):
            best, bd = (bbox, t), d
    return best


SENT_END = (".", "!", "?", "…", '"', "”", ":")


def complete_sentence(blocks, pick):
    """Grow the picked text until it is a whole sentence: add the pieces that continue it
    (same line to the right / the line below) and the pieces it continues from."""
    (x, y, w, h), text = pick
    used = {i for i, b in enumerate(blocks) if b == pick}
    for _ in range(8):
        grown = False
        for i, ((bx, by, bw, bh), bt) in enumerate(blocks):
            if i in used:
                continue
            lh = max(8.0, bh if bh < 3 * h else h)
            ends = text.rstrip().endswith(SENT_END)
            row_now = abs((by + bh / 2) - (y + h - lh / 2)) < 0.6 * lh          # aligned with my last line
            row_first = abs((by + bh / 2) - (y + lh / 2)) < 0.6 * lh            # aligned with my first line
            hover_x = min(bx + bw, x + w) - max(bx, x) > 0 or abs(bx - x) < 2 * lh
            gap_r = bx - (x + w)
            # same line: join only a real continuation (starts lowercase) or a very small gap,
            # so separate buttons like "History" "Save" never merge
            after = (not ends) and (
                (row_now and 0 <= gap_r < 5 * lh and (bt[:1].islower() or gap_r < 1.5 * lh)) or
                (0 <= by - (y + h) < 1.6 * lh and hover_x))
            before = text[:1].islower() and not bt.rstrip().endswith(SENT_END) and (
                (row_first and 0 <= x - (bx + bw) < 5 * lh) or
                (0 <= y - (by + bh) < 1.6 * lh and hover_x))
            if after or before:
                text = (text + " " + bt) if after else (bt + " " + text)
                nx, ny = min(x, bx), min(y, by)
                w, h = max(x + w, bx + bw) - nx, max(y + h, by + bh) - ny
                x, y = nx, ny
                used.add(i)
                grown = True
        if not grown:
            break
    return (x, y, w, h), " ".join(text.split())


def multi_pass(img, ox, oy, min_conf, accept, passes=("normal", "white", "dark"), **kw):
    """Read the image with the normal settings first; if nothing usable comes out, try again
    tuned for bright text (subtitles, outlined game text) and for inverted colors."""
    last = []
    for pre in passes:
        try:
            blocks = ocr_blocks(img, ox, oy, min_conf, pre=pre, strict=False, **kw)
        except Exception:
            blocks = []
        r = accept(blocks)
        if r:
            return r, blocks
        last = blocks
    return None, last


def default_subs_region(m):
    """Bottom band of the screen, where subtitles and game dialogue boxes usually are."""
    return {"left": m["left"] + int(m["width"] * 0.08), "top": m["top"] + int(m["height"] * 0.66),
            "width": int(m["width"] * 0.84), "height": int(m["height"] * 0.32)}


def subs_text(blocks):
    """Turn what was read in the subtitle band into one line of dialogue.
    Small text (watermarks, menu buttons) is dropped; a short Capitalized line on its own
    above the dialogue is the speaker's name."""
    blocks = [b if len(b) == 4 else (b[0], b[1], b[0][3], 100.0) for b in blocks]
    # drop menu buttons and unsure reads (watermarks, decorations read as letters)
    keep = [b for b in blocks if not (norm(b[1]) in GLOSS and len(b[1].split()) <= 2) and b[3] >= 62]
    if not keep:
        return None
    big = max(b[2] for b in keep)
    keep = [b for b in keep if b[2] >= 0.6 * big]
    keep.sort(key=lambda b: (b[0][1], b[0][0]))
    speaker, speaker_box, parts, boxes = None, None, [], []
    for bbox, t, _, _ in keep:
        words = t.split()
        if (speaker is None and not parts and len(keep) > 1 and len(words) <= 2
                and all(w[:1].isupper() for w in words) and not t.rstrip().endswith(SENT_END)):
            speaker, speaker_box = t, bbox
            continue
        parts.append(t); boxes.append(bbox)
    if not parts:
        return None
    x = min(b[0] for b in boxes); y = min(b[1] for b in boxes)
    x2 = max(b[0] + b[2] for b in boxes); y2 = max(b[1] + b[3] for b in boxes)
    allb = boxes + ([speaker_box] if speaker_box else [])
    ax = min(b[0] for b in allb); ay = min(b[1] for b in allb)
    ax2 = max(b[0] + b[2] for b in allb); ay2 = max(b[1] + b[3] for b in allb)
    return {"speaker": speaker, "text": " ".join(" ".join(parts).split()), "bbox": (x, y, x2 - x, y2 - y),
            "bbox_all": (ax, ay, ax2 - ax, ay2 - ay)}


def box_changed(a, b):
    """True when the text inside a box is different (e.g. the next dialogue line)."""
    if a is None or b is None or a.shape != b.shape:
        return True
    return float(np.mean(np.abs(a - b) > 40)) > 0.015


def same_text(a, b):
    """True when two OCR reads are the same sentence (small read differences allowed)."""
    if a == b:
        return True
    if not a or not b:
        return False
    import difflib
    return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio() > 0.88


# ------------------------------------------------------------------ overlay
class Overlay:
    """Full-screen, transparent, click-through layer that draws the translations."""

    def __init__(self, app):
        self.app = app
        m = app.monitor
        o = tk.Toplevel(app.root)
        o.overrideredirect(True)
        o.attributes("-topmost", True)
        o.configure(bg=KEY)
        o.attributes("-transparentcolor", KEY)
        o.geometry(f'{m["width"]}x{m["height"]}+{m["left"]}+{m["top"]}')
        self.cv = tk.Canvas(o, bg=KEY, highlightthickness=0, bd=0)
        self.cv.pack(fill="both", expand=True)
        self.win = o
        o.update_idletasks()
        self.hwnd = set_exstyle(o, add=WS_EX_LAYERED | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE)
        self.excluded = exclude_from_capture(o)
        self.occupied = []
        self.labels = []
        self.visible = True

    def clear(self):
        self.cv.delete("lbl")
        self.labels = []
        self.app.label_rects = []

    def set_occupied(self, boxes):
        m = self.app.monitor
        self.occupied = [(x - m["left"], y - m["top"], x - m["left"] + w, y - m["top"] + h)
                         for (x, y, w, h) in boxes]

    def set_visible(self, v):
        self.visible = v
        for tag in ("lbl", "hov", "sub"):
            self.cv.itemconfigure(tag, state="normal" if v else "hidden")

    def _hits(self, r):
        for o in self.occupied + self.labels:
            if r[0] < o[2] - 2 and r[2] > o[0] + 2 and r[1] < o[3] - 2 and r[3] > o[1] + 2:
                return True
        return False

    def add(self, bbox, text):
        a = self.app; cv = self.cv; m = a.monitor
        W, H = m["width"], m["height"]
        x, y, w, h = bbox
        x -= m["left"]; y -= m["top"]
        pad, gap = 5, 8
        maxw = int(max(180, min(520, max(w, 260))))
        tid = cv.create_text(0, 0, text=text, fill=a.cfg["text_color"], font=a.font,
                             width=maxw, anchor="nw", justify="right", tags=("lbl",))
        x1, y1, x2, y2 = cv.bbox(tid)
        bw, bh = (x2 - x1) + 2 * pad, (y2 - y1) + 2 * pad
        if a.cfg["position"] == "below":
            cands = [(x, y + h + gap // 2), (x + w - bw, y + h + gap // 2), (x, y - bh - gap // 2)]
        else:
            cy = y + (h - bh) / 2 if bh < h else y
            cands = [(x + w + gap, cy), (x - gap - bw, cy), (x, y + h + gap // 2), (x, y - bh - gap // 2)]

        def clamp(cx, cy):
            return min(max(0, cx), W - bw), min(max(0, cy), H - bh)

        chosen = None
        for cx, cy in cands:
            cx, cy = clamp(cx, cy)
            r = (cx, cy, cx + bw, cy + bh)
            if not self._hits(r):
                chosen = r
                break
        if chosen is None:
            cx, cy = clamp(*cands[0])
            for _ in range(12):
                if not self._hits((cx, cy, cx + bw, cy + bh)):
                    break
                cy = min(cy + bh * 0.6, H - bh)
            chosen = (cx, cy, cx + bw, cy + bh)

        self._decorate(tid, text, maxw, chosen[0], chosen[1], bw, bh, pad, "lbl")
        if not self.visible:
            cv.itemconfigure("lbl", state="hidden")
        self.labels.append(chosen)
        a.label_rects = list(self.labels)

    def _decorate(self, tid, text, maxw, cx, cy, bw, bh, pad, tag):
        """Place the text item and draw the chosen style behind it."""
        a = self.app; cv = self.cv
        cv.coords(tid, cx + pad, cy + pad)
        style = a.cfg.get("style", "box")
        if style == "box":
            rid = cv.create_rectangle(cx, cy, cx + bw, cy + bh, fill=a.cfg["label_bg"],
                                      outline=a.cfg["label_bg"], tags=(tag,))
            cv.tag_lower(rid, tid)
        elif style == "outline":
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1), (-1, 1), (1, -1)):
                sid = cv.create_text(cx + pad + dx, cy + pad + dy, text=text, fill="#000000", font=a.font,
                                     width=maxw, anchor="nw", justify="right", tags=(tag,))
                cv.tag_lower(sid, tid)

    # ---- hover mode: one translation under the text the mouse points at
    def clear_hover(self):
        self.cv.delete("hov")

    def show_hover(self, bbox, text):
        a = self.app; cv = self.cv; m = a.monitor
        self.clear_hover()
        W, H = m["width"], m["height"]
        x, y, w, h = bbox
        x -= m["left"]; y -= m["top"]
        pad, gap = 6, 6
        maxw = int(max(260, min(760, w + 40)))
        tid = cv.create_text(0, 0, text=text, fill=a.cfg["text_color"], font=a.font,
                             width=maxw, anchor="nw", justify="right", tags=("hov",))
        x1, y1, x2, y2 = cv.bbox(tid)
        bw, bh = (x2 - x1) + 2 * pad, (y2 - y1) + 2 * pad
        cx = min(max(0, x + w - bw), W - bw)          # right-aligned with the English text
        cy = y + h + gap
        if cy + bh > H:
            cy = max(0, y - bh - gap)
        self._decorate(tid, text, maxw, cx, cy, bw, bh, pad, "hov")
        if not self.visible:
            cv.itemconfigure("hov", state="hidden")

    # ---- subtitle mode: one big translation line above the dialogue
    def clear_subs(self):
        self.cv.delete("sub")

    def show_subs(self, bbox, text, speaker=None):
        a = self.app; cv = self.cv; m = a.monitor
        self.clear_subs()
        W, H = m["width"], m["height"]
        x, y, w, h = bbox
        x -= m["left"]; y -= m["top"]
        if speaker:
            text = "‏" + speaker + ": " + text      # RLM keeps the line right-to-left
        pad = 8
        maxw = int(min(W - 80, max(700, w + 60)))
        tid = cv.create_text(0, 0, text=text, fill=a.cfg["text_color"], font=a.sub_font,
                             width=maxw, anchor="nw", justify="center", tags=("sub",))
        x1, y1, x2, y2 = cv.bbox(tid)
        bw, bh = (x2 - x1) + 2 * pad, (y2 - y1) + 2 * pad
        cx = min(max(0, x + w / 2 - bw / 2), W - bw)
        cy = y - bh - 10
        if cy < 0:
            cy = min(H - bh, y + h + 10)
        font_backup = a.font
        a.font = a.sub_font                  # _decorate draws the outline with a.font
        try:
            self._decorate(tid, text, maxw, cx, cy, bw, bh, pad, "sub")
        finally:
            a.font = font_backup
        if not self.visible:
            cv.itemconfigure("sub", state="hidden")

    def flash(self, reg):
        m = self.app.monitor
        x, y = reg["left"] - m["left"], reg["top"] - m["top"]
        self.cv.delete("flash")
        self.cv.create_rectangle(x, y, x + reg["width"], y + reg["height"], outline="#00ff88",
                                 width=3, tags=("flash",))
        self.app.root.after(1200, lambda: self.cv.delete("flash"))


# ------------------------------------------------------------------ toolbar at the top of the screen
class Handle:
    """Floating toolbar: start/stop, the three modes, region, settings. Draggable and collapsible."""
    MODES = (("hover", "تأشير بالماوس"), ("subs", "أفلام وحوار"), ("auto", "الشاشة كلها"))
    BG, BTN, ON, FG = "#1c1d22", "#2e3038", "#3d7be0", "#ececf0"

    def __init__(self, app):
        self.app = app
        t = tk.Toplevel(app.root)
        t.overrideredirect(True)
        t.attributes("-topmost", True)
        t.attributes("-alpha", 0.95)
        t.configure(bg=self.BG)
        self.win = t
        self.F = ("Segoe UI", 10, "bold")
        self.FS = ("Segoe UI", 9)
        self.bar = tk.Frame(t, bg=self.BG)
        self.bar.pack(padx=5, pady=4)
        self.collapsed = bool(app.cfg.get("toolbar_collapsed", False))
        self.mode_var = tk.StringVar(value=app.cfg["mode"])
        self.status_text = ""
        self._build_menu()
        self._build()
        t.update_idletasks()
        m = app.monitor
        pos = app.cfg.get("toolbar_pos")
        if pos:
            x, y = int(pos[0]), int(pos[1])
        else:
            x, y = m["left"] + (m["width"] - t.winfo_reqwidth()) // 2, m["top"] + 6
        t.geometry(f"+{x}+{y}")
        t.update_idletasks()
        exclude_from_capture(t)
        self.refresh()

    # ---- building
    def _btn(self, text, cmd, bg=None, font=None, padx=10):
        b = tk.Label(self.bar, text=text, font=font or self.F, fg=self.FG, bg=bg or self.BTN,
                     padx=padx, pady=4, cursor="hand2")
        b.bind("<Button-1>", lambda e: cmd(e))
        b.bind("<Button-3>", self._menu_at)
        b.pack(side="right", padx=2)
        return b

    def _build(self):
        for w in self.bar.winfo_children():
            w.destroy()
        grip = tk.Label(self.bar, text="⠇⠇", font=("Segoe UI Symbol", 11), fg="#8a8d99",
                        bg=self.BG, cursor="fleur", padx=4)
        grip.pack(side="right")
        grip.bind("<ButtonPress-1>", self._press)
        grip.bind("<B1-Motion>", self._motion)
        grip.bind("<ButtonRelease-1>", self._release)
        brand = tk.Label(self.bar, text=t(APP_NAME), font=("Segoe UI", 11, "bold"), fg="#7fa8ff",
                         bg=self.BG, padx=6, cursor="hand2")
        brand.pack(side="right")
        brand.bind("<Button-1>", lambda e: self.app.show_about())
        brand.bind("<Button-3>", self._menu_at)
        self.run_btn = self._btn(t("▶  تشغيل"), lambda e: self.app.toggle())
        self.mode_btns = {}
        if not self.collapsed:
            for key, label in self.MODES:
                self.mode_btns[key] = self._btn(t(label), lambda e, k=key: self.app.set_mode(k))
            self._btn(t("⬚  المنطقة"), lambda e: self.app.select_region(), font=self.FS)
            self._btn(t("⚙  الإعدادات"), self._menu_below, font=self.FS)
            self.status = tk.Label(self.bar, text=self.status_text, font=self.FS, fg="#9fa3b0",
                                   bg=self.BG, padx=6, width=12, anchor="e")
            self.status.pack(side="right")
            self._btn("—", lambda e: self._collapse(True), bg=self.BG, padx=6)
        else:
            self.status = None
            self._btn("☰", lambda e: self._collapse(False), bg=self.BG, padx=6)

    def _collapse(self, v):
        self.collapsed = v
        self.app.set_cfg("toolbar_collapsed", v)
        self._build()
        self.refresh()

    def refresh(self, busy=None):
        a = self.app
        if not a.ready:
            self.run_btn.config(text=t("…  يجهّز"), bg="#555861")
        elif a.running:
            self.run_btn.config(text=t("⏸  إيقاف"), bg="#b33a3a")
        else:
            self.run_btn.config(text=t("▶  تشغيل"), bg="#2d7d46")
        for k, b in self.mode_btns.items():
            b.config(bg=self.ON if a.cfg["mode"] == k else self.BTN)
        if busy is not None and self.status is not None:
            self.status.config(fg="#f5c518" if busy else "#9fa3b0")

    def set_status(self, text):
        self.status_text = text
        if self.status is not None:
            self.status.config(text=text)

    # ---- dragging
    def _press(self, e):
        self._sx, self._sy = e.x_root, e.y_root
        self._wx, self._wy = self.win.winfo_x(), self.win.winfo_y()

    def _motion(self, e):
        self.win.geometry(f"+{self._wx + e.x_root - self._sx}+{self._wy + e.y_root - self._sy}")

    def _release(self, e):
        self.app.set_cfg("toolbar_pos", [self.win.winfo_x(), self.win.winfo_y()])

    # ---- settings menu
    def _menu_below(self, e):
        w = e.widget
        self.menu.tk_popup(w.winfo_rootx(), w.winfo_rooty() + w.winfo_height())

    def _menu_at(self, e):
        self.menu.tk_popup(e.x_root, e.y_root)

    def _build_menu(self):
        a = self.app
        F = ("Segoe UI", 10)
        m = tk.Menu(self.win, tearoff=0, font=F)
        m.add_command(label=t("إخفاء / إظهار الترجمة     Ctrl+Shift+H"), command=a.toggle_visible)
        m.add_separator()
        self.style_var = tk.StringVar(value=a.cfg["style"])
        sm = tk.Menu(m, tearoff=0, font=F)
        for label, v in ((t("خلفية داكنة"), "box"), (t("شفافة مع إطار للحروف"), "outline"),
                         (t("شفافة بدون إطار"), "plain")):
            sm.add_radiobutton(label=label, variable=self.style_var, value=v,
                               command=lambda: a.set_cfg("style", self.style_var.get(), rerender=True))
        sm.add_separator()
        sm.add_command(label=t("لون الخلفية الداكنة..."), command=a.pick_bg_color)
        m.add_cascade(label=t("شكل الترجمة"), menu=sm)
        cm2 = tk.Menu(m, tearoff=0, font=F)
        for label, v in ((t("أبيض"), "#ffffff"), (t("أصفر"), "#ffe14d"), (t("أخضر فاتح"), "#7dff9a"),
                         (t("سماوي"), "#6fe3ff"), (t("وردي"), "#ff8fd1")):
            cm2.add_command(label=label, command=lambda v=v: a.set_cfg("text_color", v, rerender=True))
        cm2.add_separator()
        cm2.add_command(label=t("لون آخر..."), command=a.pick_text_color)
        m.add_cascade(label=t("لون الخط"), menu=cm2)
        fm = tk.Menu(m, tearoff=0, font=F)
        fm.add_command(label=t("تكبير الخط  A+"), command=lambda: a.font_step(1))
        fm.add_command(label=t("تصغير الخط  A-"), command=lambda: a.font_step(-1))
        m.add_cascade(label=t("حجم الخط"), menu=fm)
        self.pos_var = tk.StringVar(value=a.cfg["position"])
        pm = tk.Menu(m, tearoff=0, font=F)
        pm.add_radiobutton(label=t("جنب النص"), variable=self.pos_var, value="beside",
                           command=lambda: a.set_cfg("position", self.pos_var.get(), rerender=True))
        pm.add_radiobutton(label=t("تحت النص"), variable=self.pos_var, value="below",
                           command=lambda: a.set_cfg("position", self.pos_var.get(), rerender=True))
        m.add_cascade(label=t("مكان الترجمة (وضع الشاشة كلها)"), menu=pm)
        rm = tk.Menu(m, tearoff=0, font=F)
        rm.add_command(label=t("تحديد منطقة للوضع الحالي...     Ctrl+Shift+R"), command=a.select_region)
        rm.add_command(label=t("وضع الشاشة كلها: كامل الشاشة"), command=a.full_screen)
        rm.add_command(label=t("وضع الأفلام: الشريط الافتراضي أسفل الشاشة"), command=a.reset_subs_region)
        m.add_cascade(label=t("المناطق"), menu=rm)
        m.add_separator()
        self.conf_var = tk.IntVar(value=a.cfg["min_conf"])
        cm = tk.Menu(m, tearoff=0, font=F)
        for label, v in ((t("دقيقة (أخطاء أقل)"), 70), (t("عادية"), 55), (t("متساهلة (تلقط نص أكثر)"), 40)):
            cm.add_radiobutton(label=label, variable=self.conf_var, value=v,
                               command=lambda: a.set_cfg("min_conf", self.conf_var.get(), rescan=True))
        m.add_cascade(label=t("حساسية القراءة"), menu=cm)
        self.engine_var = tk.StringVar(value="argos" if a.cfg["engine"] == "argos" else "nllb")
        em = tk.Menu(m, tearoff=0, font=F)
        em.add_radiobutton(label=t("دقيق: NLLB (ترجمة أطبع)"), variable=self.engine_var, value="nllb",
                           state="normal" if nllb_available() else "disabled",
                           command=lambda: a.set_engine(self.engine_var.get()))
        em.add_radiobutton(label=t("سريع: Argos (أخف)"), variable=self.engine_var, value="argos",
                           state="normal" if ARGOS_OK else "disabled",
                           command=lambda: a.set_engine(self.engine_var.get()))
        if ARGOS_OK:
            m.add_cascade(label=t("محرّك الترجمة"), menu=em)
        m.add_separator()
        m.add_command(label=t("نماذج الترجمة..."), command=a.show_models)
        self.lang_var = tk.StringVar(value=a.cfg.get("lang", "ar"))
        lm = tk.Menu(m, tearoff=0, font=F)
        lm.add_radiobutton(label="العربية", variable=self.lang_var, value="ar",
                           command=lambda: a.set_language("ar"))
        lm.add_radiobutton(label="English", variable=self.lang_var, value="en",
                           command=lambda: a.set_language("en"))
        m.add_cascade(label=t("اللغة / Language"), menu=lm)
        m.add_separator()
        m.add_command(label=t("تعديل قاموس المصطلحات"), command=a.edit_glossary)
        m.add_command(label=t("تحديث القاموس بعد التعديل"), command=a.reload_glossary)
        m.add_separator()
        m.add_command(label=t("التحقق من التحديثات"), command=lambda: a.check_updates(manual=True))
        self.auto_upd_var = tk.BooleanVar(value=bool(a.cfg.get("auto_update", True)))
        m.add_checkbutton(label=t("فحص التحديثات تلقائيًا"), variable=self.auto_upd_var,
                          command=lambda: a.set_cfg("auto_update", bool(self.auto_upd_var.get())))
        m.add_command(label=t("طريقة الاستخدام"), command=a.show_welcome)
        m.add_command(label=t("حول ترجمان"), command=a.show_about)
        m.add_separator()
        m.add_command(label=t("خروج"), command=a.quit)
        self.menu = m


# ------------------------------------------------------------------ app
class App:
    def __init__(self, test=False, cfg_path=None):
        self.cfg_path = cfg_path or CFG
        self.cfg = load_cfg(self.cfg_path)
        global LANG
        LANG = "en" if self.cfg.get("lang") == "en" else "ar"
        set_engine_pref(self.cfg["engine"])
        set_model_pref(self.cfg.get("model", "base"))
        self.dl = None              # running model download
        self.root = tk.Tk()
        self.root.withdraw()
        with mss.mss() as s:
            mon = s.monitors[1]
        self.monitor = {k: int(mon[k]) for k in ("left", "top", "width", "height")}
        self.font = tkfont.Font(family="Segoe UI", size=int(self.cfg["font_size"]), weight="bold")
        self.sub_font = tkfont.Font(family="Segoe UI", size=int(self.cfg["font_size"] * 1.25), weight="bold")
        self.q = queue.Queue()
        self.running = False
        self.visible = True
        self.ready = test
        self.stop = False
        self.force = False
        self.stats = None
        self.label_rects = []
        self.frame_occ, self.frame_items = [], []
        self.hover_item = None
        self.subs_item = None
        self._kprev = {}
        self.overlay = Overlay(self)
        self.excluded = self.overlay.excluded
        try:
            self.root.iconbitmap(default=ICON)
        except Exception:
            pass
        self.handle = None if test else Handle(self)
        if not test and not self.cfg.get("welcome_shown"):
            self.root.after(600, self.show_welcome)
        if not test and self.cfg.get("auto_update", True) and \
                time.time() - float(self.cfg.get("last_update_check") or 0) > 24 * 3600:
            self.root.after(8000, self.check_updates)
        self.root.after(40, self._pump)
        if not test:
            self.root.after(100, self._hotkeys)
            self.root.after(1500, self._keep_top)
            threading.Thread(target=self._worker, daemon=True).start()

    # ---------- settings helpers
    def set_cfg(self, k, v, rerender=False, rescan=False):
        self.cfg[k] = v
        save_cfg(self.cfg, self.cfg_path)
        if rerender:
            self.rerender()
        if rescan:
            self.force = True

    def rerender(self):
        items = list(self.frame_items)
        self.overlay.clear()
        self.overlay.set_occupied(self.frame_occ)
        for b, t in items:
            self.overlay.add(b, t)
        if self.hover_item:
            self.overlay.show_hover(*self.hover_item)
        if self.subs_item:
            self.overlay.show_subs(*self.subs_item)

    def set_mode(self, mode):
        self.cfg["mode"] = mode
        save_cfg(self.cfg, self.cfg_path)
        self.overlay.clear(); self.overlay.clear_hover(); self.overlay.clear_subs()
        self.frame_occ, self.frame_items, self.hover_item, self.subs_item = [], [], None, None
        self.force = True
        if mode == "subs":
            self.overlay.flash(self.cfg.get("subs_region") or default_subs_region(self.monitor))
        if self.handle:
            self.handle.mode_var.set(mode)
            self.handle.refresh()

    def set_engine(self, eng):
        set_engine_pref(eng)
        self.set_cfg("engine", eng, rescan=True)

    def toggle_mode(self):
        order = ["hover", "subs", "auto"]
        self.set_mode(order[(order.index(self.cfg["mode"]) + 1) % 3] if self.cfg["mode"] in order else "hover")

    def font_step(self, d):
        size = max(9, min(40, int(self.cfg["font_size"]) + d))
        self.font.configure(size=size)
        self.sub_font.configure(size=int(size * 1.25))
        self.set_cfg("font_size", size, rerender=True)

    def pick_text_color(self):
        c = colorchooser.askcolor(color=self.cfg["text_color"], parent=self.handle.win)[1]
        if c:
            self.set_cfg("text_color", c, rerender=True)

    def pick_bg_color(self):
        c = colorchooser.askcolor(color=self.cfg["label_bg"], parent=self.handle.win)[1]
        if c:
            self.set_cfg("label_bg", c, rerender=True)

    def edit_glossary(self):
        try:
            subprocess.Popen(["notepad.exe", GLOSS_PATH])
        except Exception:
            pass

    def reload_glossary(self):
        load_glossary()
        self.force = True

    # ---------- actions
    def toggle(self):
        if not self.ready:
            return
        self.running = not self.running
        if not self.running:
            self.overlay.clear(); self.overlay.clear_hover(); self.overlay.clear_subs()
            self.frame_occ, self.frame_items, self.hover_item, self.subs_item = [], [], None, None
        else:
            self.force = True
        if self.handle:
            self.handle.refresh()

    def toggle_visible(self):
        self.visible = not self.visible
        self.overlay.set_visible(self.visible)

    def full_screen(self):
        self.set_cfg("region", None, rescan=True)
        self.overlay.flash(self.monitor)

    def reset_subs_region(self):
        self.set_cfg("subs_region", None, rescan=True)
        self.overlay.flash(default_subs_region(self.monitor))

    def select_region(self):
        m = self.monitor
        subs = self.cfg.get("mode") == "subs"
        key = "subs_region" if subs else "region"
        msg = (t("اسحب فوق مكان الترجمة أو صندوق الحوار") if subs
               else t("اسحب فوق المنطقة اللي تبي تترجمها (مثل نافذة اللعبة)")) + t("  —  Esc للإلغاء")
        s = tk.Toplevel(self.root)
        s.overrideredirect(True)
        s.attributes("-topmost", True)
        s.attributes("-alpha", 0.30)
        s.configure(bg="black")
        s.geometry(f'{m["width"]}x{m["height"]}+{m["left"]}+{m["top"]}')
        cv = tk.Canvas(s, bg="black", highlightthickness=0, cursor="crosshair")
        cv.pack(fill="both", expand=True)
        cv.create_text(m["width"] // 2, 60, text=msg, fill="white", font=("Segoe UI", 18, "bold"))
        st = {}

        def press(e):
            st["x0"], st["y0"] = e.x, e.y
            st["r"] = cv.create_rectangle(e.x, e.y, e.x, e.y, outline="#00ff88", width=3)

        def motion(e):
            if "r" in st:
                cv.coords(st["r"], st["x0"], st["y0"], e.x, e.y)

        def release(e):
            if "x0" not in st:
                return
            x0, y0 = min(st["x0"], e.x), min(st["y0"], e.y)
            x1, y1 = max(st["x0"], e.x), max(st["y0"], e.y)
            s.destroy()
            if x1 - x0 > 30 and y1 - y0 > 20:
                reg = {"left": x0 + m["left"], "top": y0 + m["top"], "width": x1 - x0, "height": y1 - y0}
                self.set_cfg(key, reg, rescan=True)
                self.overlay.flash(reg)

        cv.bind("<ButtonPress-1>", press)
        cv.bind("<B1-Motion>", motion)
        cv.bind("<ButtonRelease-1>", release)
        s.bind("<Escape>", lambda e: s.destroy())
        s.focus_force()

    # ---------- welcome / about windows
    def _dialog(self, title, w, h):
        d = tk.Toplevel(self.root)
        d.title(title)
        d.configure(bg="#16171c")
        d.resizable(False, False)
        d.attributes("-topmost", True)
        m = self.monitor
        d.geometry(f"{w}x{h}+{m['left'] + (m['width'] - w) // 2}+{m['top'] + (m['height'] - h) // 2}")
        return d

    def _rtl_label(self, parent, text, size=11, color="#d9dbe3", bold=False, pady=2):
        rtl = LANG != "en"
        lb = tk.Label(parent, text=text, font=("Segoe UI", size, "bold" if bold else "normal"), fg=color,
                      bg=parent["bg"], justify="right" if rtl else "left", anchor="e" if rtl else "w",
                      wraplength=520)
        lb.pack(fill="x", padx=24, pady=pady)
        return lb

    def _button(self, parent, text, cmd, bg="#3d7be0"):
        b = tk.Label(parent, text=text, font=("Segoe UI", 11, "bold"), fg="white", bg=bg,
                     padx=22, pady=7, cursor="hand2")
        b.bind("<Button-1>", lambda e: cmd())
        return b

    def show_welcome(self):
        d = self._dialog(t("مرحبًا بك في ترجمان"), 580, 470)
        self._rtl_label(d, t("ترجمان"), 22, "#7fa8ff", True, (18, 0))
        self._rtl_label(d, t("يترجم أي نص إنجليزي على شاشتك إلى العربي، مباشرة وبدون إنترنت."), 11, "#9fa3b0")
        tk.Frame(d, bg="#2e3038", height=1).pack(fill="x", padx=24, pady=10)
        for head, body in (
                (t("تأشير بالماوس"), t("وقّف الماوس على أي جملة، تطلع ترجمتها جنبها.")),
                (t("أفلام وحوار"), t("يترجم الكلام اللي يطلع أسفل الشاشة تلقائيًا، للأفلام والقصص.")),
                (t("الشاشة كلها"), t("يترجم كل النصوص الظاهرة على الشاشة، كل نص في مكانه.")),
        ):
            self._rtl_label(d, head, 12, "#ececf0", True, (6, 0))
            self._rtl_label(d, body, 10, "#b4b7c2")
        tk.Frame(d, bg="#2e3038", height=1).pack(fill="x", padx=24, pady=10)
        self._rtl_label(d, t("اختصارات: Ctrl+Shift+T تشغيل/إيقاف   •   Ctrl+Shift+M تبديل الوضع   •   Ctrl+Shift+H إخفاء   •   Ctrl+Shift+R تحديد منطقة"), 9, "#8a8d99")
        self._rtl_label(d, t("الشريط أعلى الشاشة: اسحبه من النقاط، وكلك يمين عليه للإعدادات."), 9, "#8a8d99")

        def done():
            self.set_cfg("welcome_shown", True)
            d.destroy()
        b = self._button(d, t("ابدأ"), done)
        b.pack(pady=14)
        d.protocol("WM_DELETE_WINDOW", done)

    def set_language(self, lang):
        global LANG
        LANG = "en" if lang == "en" else "ar"
        self.set_cfg("lang", LANG)
        if self.handle:
            self.handle._build_menu()
            self.handle._build()
            self.handle.refresh()
            self.handle.set_status(t("جاهز") if self.ready else t("يجهّز المترجم..."))

    def set_model(self, mid):
        if not model_ready(mid):
            return
        self.set_cfg("model", mid)
        set_model_pref(mid)
        self._status(t("يجهّز المترجم..."))
        threading.Thread(target=lambda: (translate("Hello"), self._status(t("جاهز"))), daemon=True).start()

    def show_models(self):
        if getattr(self, "_models_win", None) is not None and self._models_win.winfo_exists():
            self._models_win.lift(); return
        d = self._dialog(t("نماذج الترجمة"), 620, 560)
        self._models_win = d
        self._rtl_label(d, t("نماذج الترجمة"), 18, "#7fa8ff", True, (16, 2))
        self._rtl_label(d, t("التحميل من الموقع الأصلي (Hugging Face) مرة وحدة، وبعدها يشتغل بدون إنترنت."), 9, "#9fa3b0")
        ram = total_ram_gb()
        self._rtl_label(d, f"{t('ذاكرة جهازك')}: {ram:.0f} GB", 9, "#9fa3b0")
        body = tk.Frame(d, bg=d["bg"]); body.pack(fill="both", expand=True, pady=6)
        side = "right" if LANG != "en" else "left"

        def render():
            for w in body.winfo_children():
                w.destroy()
            for m in MODELS:
                card = tk.Frame(body, bg="#1f2027", highlightthickness=1,
                                highlightbackground="#3d7be0" if MODEL_PREF == m["id"] else "#2e3038")
                card.pack(fill="x", padx=20, pady=5)
                self._rtl_label(card, t(m["name"]) + ("   •   " + t("الحجم") + " " + m["size"] if m["size"] else
                                                     "   •   " + t("مضمّن")), 12, "#ececf0", True, (8, 0))
                self._rtl_label(card, t(m["desc"]), 9, "#b4b7c2")
                if ram + 0.5 < m["ram"]:
                    self._rtl_label(card, t("تنبيه: ذاكرة جهازك أقل من المطلوب لهذا النموذج."), 9, "#f5c518")
                row = tk.Frame(card, bg=card["bg"]); row.pack(fill="x", padx=16, pady=(4, 10))
                if self.dl and self.dl["id"] == m["id"]:
                    self.dl["label"] = tk.Label(row, text=t("يحمّل") + "...", font=("Segoe UI", 10),
                                                fg="#f5c518", bg=card["bg"])
                    self.dl["label"].pack(side=side, padx=4)
                    self._button(row, t("إلغاء"), lambda: self.dl.update(cancel=True), "#b33a3a").pack(side=side, padx=4)
                elif MODEL_PREF == m["id"] and model_ready(m["id"]):
                    tk.Label(row, text="✔ " + t("مفعّل"), font=("Segoe UI", 10, "bold"), fg="#7dff9a",
                             bg=card["bg"]).pack(side=side, padx=4)
                elif model_ready(m["id"]):
                    self._button(row, t("تفعيل"), lambda i=m["id"]: (self.set_model(i), render())).pack(side=side, padx=4)
                elif self.dl is None:
                    self._button(row, t("تحميل"), lambda mm=m: self._download(mm, render)).pack(side=side, padx=4)
                import webbrowser
                self._button(row, t("صفحة النموذج"), lambda u=m["page"]: webbrowser.open(u),
                             "#2e3038").pack(side=side, padx=4)
        render()
        self._button(d, t("إغلاق"), d.destroy, "#2e3038").pack(pady=10)

    def _download(self, m, render):
        """Download a stronger model from its original page (Hugging Face) into %LOCALAPPDATA%."""
        import urllib.request, ssl
        try:                    # bundled CA list: a fresh Windows may not have every root certificate yet
            import certifi
            ctx = ssl.create_default_context(cafile=certifi.where())
        except Exception:
            ctx = ssl.create_default_context()
        st = {"id": m["id"], "done": 0, "total": 0, "cancel": False, "error": None, "finished": False, "label": None}
        self.dl = st
        render()

        def work():
            dst = model_dir(m["id"])
            os.makedirs(dst, exist_ok=True)
            try:
                urls = ["https://huggingface.co/%s/resolve/main/%s" % (m["repo"], f) for f in MODEL_FILES]
                sizes = []
                for u in urls:
                    req = urllib.request.Request(u, method="HEAD", headers={"User-Agent": "Turjuman"})
                    with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
                        sizes.append(int(r.headers.get("Content-Length") or 0))
                st["total"] = sum(sizes)
                for f, u in zip(MODEL_FILES, urls):
                    out = os.path.join(dst, f)
                    if os.path.isfile(out):
                        st["done"] += os.path.getsize(out); continue
                    part = out + ".part"
                    base = st["done"]
                    curl = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "curl.exe")
                    if os.path.isfile(curl):
                        # Windows' own curl: follows the CDN redirect and uses the system certificates
                        p = subprocess.Popen([curl, "-L", "--fail", "-s", "-A", "Turjuman", "--retry", "3",
                                              "-o", part, u], creationflags=0x08000000)
                        while p.poll() is None:
                            if st["cancel"]:
                                p.kill(); p.wait()
                                raise InterruptedError()
                            try:
                                st["done"] = base + os.path.getsize(part)
                            except OSError:
                                pass
                            time.sleep(0.3)
                        if p.returncode != 0:
                            raise RuntimeError("curl error %d" % p.returncode)
                    else:
                        req = urllib.request.Request(u, headers={"User-Agent": "Turjuman"})
                        with urllib.request.urlopen(req, timeout=60, context=ctx) as r, open(part, "wb") as fh:
                            while True:
                                if st["cancel"]:
                                    raise InterruptedError()
                                b = r.read(1 << 16)
                                if not b:
                                    break
                                fh.write(b); st["done"] += len(b)
                    st["done"] = base + os.path.getsize(part)
                    os.replace(part, out)
            except InterruptedError:
                pass
            except Exception as e:
                st["error"] = str(e)
            st["finished"] = True

        def poll():
            lb = st.get("label")
            if st["finished"]:
                self.dl = None
                if st["error"]:
                    from tkinter import messagebox
                    messagebox.showerror(t("ترجمان"), t("فشل التحميل. تأكد من الإنترنت وجرّب مرة ثانية.") +
                                         "\n\n" + st["error"])
                elif not st["cancel"] and model_ready(m["id"]):
                    self.set_model(m["id"])
                try:
                    render()
                except Exception:
                    pass
                return
            if lb is not None and lb.winfo_exists() and st["total"]:
                lb.config(text="%s  %d%%  (%.0f / %.0f MB)" % (t("يحمّل"), 100 * st["done"] / st["total"],
                                                             st["done"] / 1e6, st["total"] / 1e6))
            self.root.after(400, poll)
        threading.Thread(target=work, daemon=True).start()
        self.root.after(400, poll)

    # ---------- updates (GitHub Releases)
    @staticmethod
    def _curl():
        c = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "curl.exe")
        return c if os.path.isfile(c) else None

    @staticmethod
    def _ver(v):
        try:
            return tuple(int(x) for x in re.findall(r"\d+", v)[:3])
        except Exception:
            return (0,)

    def check_updates(self, manual=False):
        """Asks GitHub for the latest release. Nothing about the user is sent."""
        def work():
            info, err = None, None
            try:
                curl = self._curl()
                if curl:
                    r = subprocess.run([curl, "-s", "-L", "--fail", "-m", "20", "-A", "Turjuman/" + VERSION,
                                        "-H", "Accept: application/vnd.github+json", RELEASES_API],
                                       capture_output=True, timeout=30, creationflags=0x08000000)
                    data = json.loads(r.stdout.decode("utf-8")) if r.returncode == 0 else None
                else:
                    import urllib.request
                    with urllib.request.urlopen(urllib.request.Request(
                            RELEASES_API, headers={"User-Agent": "Turjuman/" + VERSION}), timeout=20) as r:
                        data = json.loads(r.read().decode("utf-8"))
                if not data:
                    raise RuntimeError("no data")
                exe = next((x for x in data.get("assets", []) if x.get("name", "").lower().endswith(".exe")), None)
                info = {"tag": data.get("tag_name", ""), "body": data.get("body") or "",
                        "page": data.get("html_url") or REPO_URL + "/releases/latest",
                        "url": exe and exe.get("browser_download_url"), "size": exe and exe.get("size") or 0,
                        "name": exe and exe.get("name") or "Turjuman-Setup.exe"}
            except Exception as e:
                err = str(e)
            res["v"] = (info, err)          # handed to the UI thread by wait() below

        def done(info, err):
            self.set_cfg("last_update_check", time.time())
            from tkinter import messagebox
            if info and self._ver(info["tag"]) > self._ver(VERSION):
                self.show_update(info)
            elif manual and info:
                messagebox.showinfo(t(APP_NAME), t("عندك آخر نسخة من ترجمان.") + "\n\n" + VERSION)
            elif manual:
                messagebox.showwarning(t(APP_NAME), t("ما قدرت أتحقق من التحديثات. تأكد من الإنترنت."))
        res = {}

        def wait():
            if "v" in res:
                done(*res["v"])
            else:
                self.root.after(300, wait)
        threading.Thread(target=work, daemon=True).start()
        self.root.after(300, wait)

    def show_update(self, info):
        d = self._dialog(t("يتوفر تحديث جديد"), 560, 460)
        self._rtl_label(d, t("يتوفر تحديث جديد"), 18, "#7fa8ff", True, (16, 2))
        self._rtl_label(d, "%s %s   •   %s %s" % (t("الإصدار"), info["tag"].lstrip("v"), t("نسختك الحالية"), VERSION),
                        10, "#9fa3b0")
        self._rtl_label(d, t("وش الجديد:"), 11, "#ececf0", True, (10, 2))
        notes = re.sub(r"<[^>]+>", "", info["body"])
        notes = re.sub(r"[*#>`]", "", notes)
        notes = "\n".join(l.strip() for l in notes.splitlines() if l.strip() and not l.strip().startswith("---"))
        box = tk.Text(d, height=9, bg="#1f2027", fg="#d9dbe3", relief="flat", wrap="word",
                      font=("Segoe UI", 10), padx=10, pady=8)
        box.insert("1.0", notes[:2000])
        box.tag_configure("dir", justify="right" if LANG != "en" else "left")
        box.tag_add("dir", "1.0", "end")
        box.config(state="disabled")
        box.pack(fill="x", padx=24)
        status = tk.Label(d, text="", font=("Segoe UI", 10), fg="#f5c518", bg=d["bg"])
        status.pack(pady=(8, 0))
        row = tk.Frame(d, bg=d["bg"]); row.pack(pady=12)
        side = "right" if LANG != "en" else "left"
        st = {"cancel": False, "busy": False}

        def update_now():
            if st["busy"] or not info["url"]:
                import webbrowser
                webbrowser.open(info["page"]); return
            st["busy"] = True
            dst = os.path.join(os.environ.get("TEMP") or DATA, info["name"])
            state = {"done": False, "ok": False}

            def dl():
                try:
                    curl = self._curl()
                    if curl:
                        p = subprocess.Popen([curl, "-L", "--fail", "-s", "--retry", "3", "-A", "Turjuman/" + VERSION,
                                              "-o", dst, info["url"]], creationflags=0x08000000)
                        while p.poll() is None:
                            if st["cancel"]:
                                p.kill(); break
                            time.sleep(0.3)
                        state["ok"] = p.returncode == 0 and not st["cancel"]
                    else:
                        import urllib.request
                        urllib.request.urlretrieve(info["url"], dst)
                        state["ok"] = True
                except Exception:
                    state["ok"] = False
                state["done"] = True

            def poll():
                if not d.winfo_exists():
                    st["cancel"] = True; return
                if not state["done"]:
                    try:
                        got = os.path.getsize(dst)
                    except OSError:
                        got = 0
                    pct = (" %d%%" % (100 * got / info["size"])) if info["size"] else ""
                    status.config(text="%s%s  (%.0f MB)" % (t("يحمّل التحديث"), pct, got / 1e6))
                    self.root.after(400, poll); return
                if not state["ok"] or (info["size"] and os.path.getsize(dst) != info["size"]):
                    status.config(text=t("فشل تحميل التحديث."), fg="#ff6b6b")
                    st["busy"] = False; return
                status.config(text=t("يثبّت التحديث، وترجمان بيفتح من جديد لحاله..."), fg="#7dff9a")
                # the installer keeps the install folder, tasks and settings, then reopens Turjuman
                subprocess.Popen([dst, "/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/CLOSEAPPLICATIONS"],
                                 close_fds=True)
                self.root.after(1500, self.quit)
            threading.Thread(target=dl, daemon=True).start()
            poll()

        def open_page():
            import webbrowser
            webbrowser.open(info["page"])
        self._button(row, t("حدّث الحين"), update_now).pack(side=side, padx=6)
        self._button(row, t("صفحة الإصدار"), open_page, "#2e3038").pack(side=side, padx=6)
        self._button(row, t("لاحقًا"), d.destroy, "#2e3038").pack(side=side, padx=6)

    def show_about(self):
        d = self._dialog(t("حول ترجمان"), 520, 360)
        self._rtl_label(d, t("ترجمان  ") + VERSION, 18, "#7fa8ff", True, (18, 4))
        self._rtl_label(d, t("مترجم شاشة مجاني، يشتغل على جهازك بالكامل. ما يرسل أي صورة أو نص لأي مكان."), 10)
        self._rtl_label(d, t("حاليًا: إنجليزي ← عربي. لغات ثانية جاية قريب."), 10, "#b4b7c2")
        tk.Frame(d, bg="#2e3038", height=1).pack(fill="x", padx=24, pady=10)
        self._rtl_label(d, t("الترجمة: نموذج NLLB-200 من Meta (رخصة CC-BY-NC 4.0، للاستخدام غير التجاري)."), 9, "#8a8d99")
        self._rtl_label(d, t("قراءة النص: Tesseract OCR (رخصة Apache 2.0)."), 9, "#8a8d99")
        row = tk.Frame(d, bg=d["bg"])
        row.pack(pady=16)

        def open_repo():
            import webbrowser
            webbrowser.open(REPO_URL)
        self._button(row, t("صفحة البرنامج على GitHub"), open_repo).pack(side="right", padx=6)
        self._button(row, t("إغلاق"), d.destroy, "#2e3038").pack(side="right", padx=6)

    def quit(self):
        self.stop = True
        self.running = False
        save_cfg(self.cfg, self.cfg_path)
        self.root.destroy()

    def run(self):
        self.root.mainloop()

    # ---------- UI loops
    def _pump(self):
        try:
            while True:
                msg = self.q.get_nowait()
                kind = msg[0]
                if kind == "frame":
                    self.frame_occ, self.frame_items = msg[1], []
                    self.overlay.clear()
                    self.overlay.set_occupied(msg[1])
                elif kind == "add":
                    if self.running:
                        self.frame_items.append((msg[1], msg[2]))
                        self.overlay.add(msg[1], msg[2])
                elif kind == "hover":
                    if self.running:
                        self.hover_item = (msg[1], msg[2])
                        self.overlay.show_hover(msg[1], msg[2])
                elif kind == "hover_clear":
                    self.hover_item = None
                    self.overlay.clear_hover()
                elif kind == "subs":
                    if self.running:
                        self.subs_item = (msg[1], msg[2], msg[3])
                        self.overlay.show_subs(msg[1], msg[2], msg[3])
                elif kind == "subs_clear":
                    self.subs_item = None
                    self.overlay.clear_subs()
                elif kind == "status" and self.handle:
                    self.handle.set_status(msg[1])
                elif kind == "busy" and self.handle:
                    self.handle.refresh(busy=msg[1])
                elif kind == "ready" and self.handle:
                    self.handle.refresh()
        except queue.Empty:
            pass
        if not self.stop:
            self.root.after(40, self._pump)

    def _hotkeys(self):
        try:
            mods = (user32.GetAsyncKeyState(0x11) & 0x8000) and (user32.GetAsyncKeyState(0x10) & 0x8000)
            for vk, fn in ((0x54, self.toggle), (0x48, self.toggle_visible), (0x52, self.select_region),
                           (0x4D, self.toggle_mode)):
                down = bool(mods and (user32.GetAsyncKeyState(vk) & 0x8000))
                if down and not self._kprev.get(vk):
                    fn()
                self._kprev[vk] = down
        except Exception:
            pass
        if not self.stop:
            self.root.after(60, self._hotkeys)

    def _keep_top(self):
        for w in (self.overlay.win, self.handle.win if self.handle else None):
            if w is not None:
                try:
                    user32.SetWindowPos(top_hwnd(w), HWND_TOPMOST, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
                except Exception:
                    pass
        if not self.stop:
            self.root.after(1500, self._keep_top)

    # ---------- capture fallback when the OS can't exclude the overlay from screenshots
    def _hide_for_grab(self):
        if self.excluded:
            return False
        user32.SetLayeredWindowAttributes(self.overlay.hwnd, KEYREF, 0, LWA_COLORKEY | LWA_ALPHA)
        time.sleep(0.03)
        return True

    def _restore_after_grab(self, hidden):
        if hidden:
            user32.SetLayeredWindowAttributes(self.overlay.hwnd, KEYREF, 255, LWA_COLORKEY | LWA_ALPHA)

    # ---------- background worker
    def _grab_safe(self, sct, reg):
        hidden = False
        try:
            hidden = self._hide_for_grab()
            return grab(sct, reg)
        finally:
            self._restore_after_grab(hidden)

    def _box_sig(self, sct, box):
        x, y, w, h = [int(v) for v in box]
        reg = {"left": x - 10, "top": y - 6, "width": max(8, int(w * 1.15) + 20), "height": max(8, h + 12)}
        img = self._grab_safe(sct, reg)
        tw = 240
        th = max(12, int(tw * reg["height"] / reg["width"]))
        return np.asarray(img.convert("L").resize((tw, th), Image.BILINEAR), dtype=np.int16)

    def _status(self, text):
        self.q.put(("status", text))

    def _worker(self):
        self._status(t("يجهّز المترجم..."))
        try:
            translate("Hello")            # loads the model once so the first real translation is fast
        except Exception:
            pass
        self.ready = True
        self.q.put(("ready",))
        self._status(t("جاهز"))
        sct = mss.mss()
        prev = last_sig = last_keys = None
        last_t = 0.0
        h_last = h_done = h_box = h_sig = None
        h_moved = h_try = h_check = 0.0
        s_prev, s_seen, s_shown = "", 0, ""
        while not self.stop:
            if not self.running:
                time.sleep(0.15)
                prev = last_sig = last_keys = None
                h_last = h_done = h_box = h_sig = None
                s_prev, s_seen, s_shown = "", 0, ""
                continue
            mode = self.cfg.get("mode")

            # ======================= mouse mode: the sentence under the pointer
            if mode == "hover":
                pt = cursor_pos()
                now = time.time()
                if pt != h_last:
                    h_last, h_moved = pt, now
                    if h_box and not inside(pt, h_box, 40):
                        self.q.put(("hover_clear",)); h_box = h_sig = None
                    time.sleep(0.05)
                    continue
                force, self.force = self.force, False
                if not force and now - h_moved < 0.35:          # wait until the pointer rests
                    time.sleep(0.05)
                    continue
                if not force and h_box and inside(pt, h_box, 6):
                    # resting on text that is already translated: re-read only if it changed
                    # (e.g. the next dialogue line appears in the same box)
                    if now - h_check < 0.5:
                        time.sleep(0.05)
                        continue
                    h_check = now
                    try:
                        if not box_changed(self._box_sig(sct, h_box), h_sig):
                            continue
                    except Exception:
                        continue
                elif not force and pt == h_done and now - h_try < 1.2:
                    time.sleep(0.05)                            # nothing here last time; retry later
                    continue
                h_done, h_try = pt, now
                reg = hover_region(pt, self.monitor)
                try:
                    img = self._grab_safe(sct, reg)
                except Exception:
                    time.sleep(0.3)
                    continue
                self.q.put(("busy", True))
                t0 = time.time()
                pick, blocks = multi_pass(img, reg["left"], reg["top"], self.cfg["min_conf"],
                                          lambda bl: pick_block(bl, pt, reach=45),
                                          split_gap=3.0, para_gap=1.3)
                if pick:
                    pick = complete_sentence(blocks, pick)
                    ar = translate(pick[1])
                    if ar:
                        self.q.put(("hover", pick[0], ar))
                        h_box = pick[0]
                        try:
                            h_sig = self._box_sig(sct, h_box)
                        except Exception:
                            h_sig = None
                        h_check = time.time()
                    self._status(f"{time.time() - t0:.1f} " + t("ث"))
                elif h_box:
                    self.q.put(("hover_clear",)); h_box = h_sig = None
                self.q.put(("busy", False))
                continue

            # ======================= movies / dialogue: a fixed band, translated automatically
            if mode == "subs":
                reg = self.cfg.get("subs_region") or default_subs_region(self.monitor)
                try:
                    img = self._grab_safe(sct, reg)
                except Exception:
                    time.sleep(0.3)
                    continue
                t0 = time.time()
                info, _ = multi_pass(img, reg["left"], reg["top"], self.cfg["min_conf"], subs_text,
                                     passes=("normal", "white"), split_gap=3.0, para_gap=1.3, with_lh=True)
                text = info["text"] if info else ""
                if same_text(text, s_prev):
                    s_seen += 1
                else:
                    s_prev, s_seen = text, 1
                # translate once the line has been read the same way twice (typing effects finish first)
                if s_seen == 2 and not same_text(text, s_shown):
                    if text:
                        self.q.put(("busy", True))
                        ar = translate(text)
                        if ar:
                            self.q.put(("subs", info["bbox_all"], ar, None))
                        self._status(f"{time.time() - t0:.1f} " + t("ث"))
                        self.q.put(("busy", False))
                    else:
                        self.q.put(("subs_clear",))
                    s_shown = text
                time.sleep(0.12)
                continue

            # ======================= whole screen: every text gets its translation beside it
            h_last = h_done = h_box = h_sig = None
            reg = self.cfg.get("region") or self.monitor
            try:
                img = self._grab_safe(sct, reg)
            except Exception:
                time.sleep(0.5)
                continue
            sig = signature(img)
            stable = not differs(sig, prev)
            prev = sig
            force, self.force = self.force, False
            need = force or (differs(sig, last_sig) and (stable or time.time() - last_t > 2.5))
            if need:
                self.q.put(("busy", True))
                t0 = time.time()
                try:
                    blocks = ocr_blocks(img, reg["left"], reg["top"], self.cfg["min_conf"])
                except Exception:
                    blocks = []
                t1 = time.time()
                keys = [b[1] for b in blocks]
                if force or keys != last_keys:
                    self.q.put(("frame", [b[0] for b in blocks]))
                    # known translations first (instant), then new sentences in small batches
                    known = [b for b in blocks if is_ready_fast(b[1])]
                    fresh = [b for b in blocks if not is_ready_fast(b[1])]
                    groups = [known] + [fresh[k:k + 6] for k in range(0, len(fresh), 6)]
                    for grp in groups:
                        if not grp:
                            continue
                        if not self.running or self.stop or self.cfg.get("mode") != "auto":
                            break
                        ars = translate_many([e for _, e in grp])
                        for (bbox, eng), ar in zip(grp, ars):
                            if ar and norm(ar) != norm(eng):
                                self.q.put(("add", bbox, ar))
                    last_keys = keys
                self.stats = (round(t1 - t0, 2), round(time.time() - t1, 2), len(blocks))
                self._status(f"{time.time() - t0:.1f} " + t("ث"))
                last_sig, last_t = sig, time.time()
                self.q.put(("busy", False))
            interval = float(self.cfg["scan_interval"])
            time.sleep(interval if self.excluded else max(0.9, interval))



if __name__ == "__main__":
    App().run()
