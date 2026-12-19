"""Stüdyo 2 (tahta) ortak parçaları: kâğıt, keçeli kalem renkleri, el yazısı, çizgi/ok/kutu/daire, çıkartma
kütüphanesi ve kalem sesi üretici. tahta.py bunları kullanır.

  python3 tahta_kit.py katalog katalog.jpg      -> çıkartma + ikon kataloğu (Semih'e göstermek için)
  python3 tahta_kit.py liste                    -> çıkartma adları

Kurallar (18.12.2026, Semih): tamamı büyük harf yok, kişi fotoğrafı yok (kisi/kisiler ikonu + el yazısı isim),
şirket logosu yok (hisse kodu yazılır). Renk kodu: kırmızı = para/rakam, lacivert = kavram, yeşil = kazanç/artı,
turuncu = ikincil/kutu, mürekkep = küçük notlar.
"""
from __future__ import annotations

import math, random, sys, wave
from functools import lru_cache
from pathlib import Path

import cairocffi as cairo
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

_B = Path(__file__).resolve().parent
PKG = _B if (_B / "fonts").exists() else _B.parent
FONTS = PKG / "fonts"
SFX = PKG / "sfx"
W, H = 1080, 1920
SR = 48000

KALEM = {"kirmizi": (214, 64, 58), "lacivert": (44, 62, 140), "yesil": (59, 140, 72), "turuncu": (227, 131, 43),
         "murekkep": (42, 42, 46), "pembe": (224, 96, 126), "gri": (138, 143, 150), "mavi": (47, 111, 208),
         "beyaz": (255, 255, 255), "sari": (246, 196, 70)}
FOSFOR = {"sari": (255, 226, 92), "pembe": (255, 170, 190), "yesil": (170, 230, 160), "gri": (210, 210, 205),
          "turuncu": (255, 196, 140), "mavi": (170, 205, 255)}
KAGIT = (242, 238, 231)

# ── Tema (19.12.2026, Semih "renkler ve yazı tipi bana göre değil"): STUDIO2_TEMA=petrol | koyu ──
import os as _os
TEMA = _os.environ.get("STUDIO2_TEMA", "kara")   # 19.12.2026 Semih: önce koyu (C), sonra referans görselle kara tahta + kart
_TEMALAR = {
    "petrol": {"kagit": (243, 244, 242), "sans": True,
               "kalem": {"kirmizi": (200, 70, 61), "lacivert": (20, 38, 43), "yesil": (31, 138, 91), "turuncu": (15, 124, 140),
                         "murekkep": (74, 90, 94), "pembe": (15, 124, 140), "mavi": (15, 124, 140)},
               "fosfor": {"sari": (191, 230, 234), "yesil": (196, 236, 214), "pembe": (191, 230, 234), "turuncu": (191, 230, 234)}},
    "kara": {"kagit": (31, 36, 37), "sans": "rc", "tebesir": True,
             "kalem": {"kirmizi": (236, 104, 88), "lacivert": (240, 240, 235), "yesil": (122, 204, 142), "turuncu": (228, 192, 96),
                       "murekkep": (186, 192, 192), "pembe": (236, 104, 88), "mavi": (126, 172, 214), "sari": (232, 196, 92),
                       "gri": (150, 158, 160)},
             "fosfor": {"sari": (232, 196, 92), "yesil": (122, 204, 142), "pembe": (236, 104, 88), "turuncu": (228, 192, 96)}},
    "koyu": {"kagit": (19, 38, 42), "sans": True,
             "kalem": {"kirmizi": (255, 122, 107), "lacivert": (242, 238, 231), "yesil": (110, 220, 154), "turuncu": (53, 194, 210),
                       "murekkep": (169, 188, 192), "pembe": (53, 194, 210), "mavi": (53, 194, 210)},
             "fosfor": {"sari": (40, 96, 104), "yesil": (34, 92, 70), "pembe": (40, 96, 104), "turuncu": (40, 96, 104)}},
}
if TEMA in _TEMALAR:
    _t = _TEMALAR[TEMA]
    KAGIT = _t["kagit"]
    KALEM.update(_t["kalem"])
    FOSFOR.update(_t["fosfor"])
SANS = _TEMALAR.get(TEMA, {}).get("sans", False)
TEBESIR = _TEMALAR.get(TEMA, {}).get("tebesir", False)


def renk(r, d="lacivert"):
    if r is None:
        r = d
    if isinstance(r, (list, tuple)):
        return tuple(r[:3])
    if str(r).startswith("#"):
        h = r.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    return KALEM.get(r, KALEM[d])


def c4(rgb, a=1.0):
    return (rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, a)


# ───────────── kolaylık eğrileri ─────────────
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ramp(t, t0, d):
    return clamp((t - t0) / d) if d > 0 else float(t >= t0)


def out3(p):
    return 1 - (1 - p) ** 3


def inout(p):
    return 3 * p * p - 2 * p * p * p


def back(p, s=1.9):
    p -= 1
    return 1 + (s + 1) * p ** 3 + s * p ** 2


# ───────────── kâğıt ─────────────
@lru_cache(maxsize=2)
def kagit(seed=1):
    """krem kâğıt dokusu (uint8 RGB) — düşük frekans lekelenme + ince grenli"""
    base = np.zeros((H, W, 3), np.float32) + np.array(KAGIT, np.float32)
    g = np.random.default_rng(seed)
    low = cv2.resize(cv2.GaussianBlur(g.normal(0, 1, (H // 16, W // 16)).astype(np.float32), (0, 0), 2), (W, H))
    mid = cv2.resize(cv2.GaussianBlur(g.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), 1), (W, H))
    grain = g.normal(0, 1.6, (H, W)).astype(np.float32)
    if TEBESIR:   # kara tahta: tebeşir tozu lekeleri + hafif vinyet
        smud = cv2.resize(cv2.GaussianBlur(g.normal(0, 1, (H // 40, W // 40)).astype(np.float32), (0, 0), 1.5), (W, H))
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        vin = 1 - 0.18 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
        d = np.clip(low * 3.0 + np.maximum(smud, 0) * 7 + mid * 1.0 + grain * 0.9, -8, 16)
        return np.clip((base + d[..., None]) * vin[..., None], 0, 255).astype(np.uint8)
    d = np.clip(low * 4.5 + mid * 1.2 + grain, -11, 9)
    return np.clip(base + d[..., None], 0, 255).astype(np.uint8)


# ───────────── yazı ─────────────
def font(kind, size):
    if SANS == "rc" and kind in ("el", "kalem", "kart", "kart_alt"):
        f = ImageFont.truetype(str(FONTS / "RobotoCondensed-VF.ttf"), max(12, int(size * {"el": 0.9, "kalem": 0.86, "kart": 1.0, "kart_alt": 1.0}[kind])))
        try:
            f.set_variation_by_axes([{"el": 500, "kalem": 700, "kart": 700, "kart_alt": 400}[kind]])
        except Exception:
            pass
        return f
    if kind in ("kart", "kart_alt"):
        return ImageFont.truetype(str(FONTS / ("Montserrat-Bold.ttf" if kind == "kart" else "Montserrat-Medium.ttf")), size)
    if SANS and kind in ("el", "kalem"):   # tema: el yazısı yerine Montserrat (Caveat'ten geniş → küçült)
        if kind == "el":
            return ImageFont.truetype(str(FONTS / "Montserrat-SemiBold.ttf"), max(12, int(size * 0.86)))
        return ImageFont.truetype(str(FONTS / "Montserrat-ExtraBold.ttf"), max(12, int(size * 0.74)))
    if kind == "el":   # küçük notlar: Caveat 600
        f = ImageFont.truetype(str(FONTS / "Caveat.ttf"), size)
        try:
            f.set_variation_by_axes([600])
        except Exception:
            pass
        return f
    if kind == "sans":
        return ImageFont.truetype(str(FONTS / "Montserrat-Bold.ttf"), size)
    return ImageFont.truetype(str(FONTS / "CaveatBrush-Regular.ttf"), size)   # keçeli kalem başlık/rakam


def yazi_sprite(metin, kind="kalem", size=96, rgb=(44, 62, 140), kontur=None, hiza="m", satir=1.05):
    """çok satırlı el yazısı → RGBA PIL (sıkı kırpılmış, pay 12 px). kontur: video üstünde okunurluk için ('beyaz'|'koyu')"""
    f = font(kind, size)
    lines = str(metin).split("\n")
    sw = max(3, size // 14) if kontur else 0
    lw = [f.getbbox(l)[2] - f.getbbox(l)[0] for l in lines]
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * satir)
    pad = 14 + sw
    im = Image.new("RGBA", (max(lw) + 2 * pad, lh * len(lines) + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sf = (255, 255, 255, 255) if kontur == "beyaz" else (25, 25, 28, 235)
    for i, l in enumerate(lines):
        x = pad + {"l": 0, "m": (max(lw) - lw[i]) / 2, "r": max(lw) - lw[i]}[hiza] - f.getbbox(l)[0]
        d.text((x, pad + i * lh), l, font=f, fill=tuple(rgb) + (255,), stroke_width=sw, stroke_fill=sf if sw else None)
    a = np.array(im)[..., 3]
    ys, xs = np.where(a > 8)
    if len(xs):
        im = im.crop((max(0, xs.min() - 6), max(0, ys.min() - 6), min(im.width, xs.max() + 7), min(im.height, ys.max() + 7)))
    return im


def pil2surf(im: Image.Image):
    """PIL RGBA → cairo ARGB32 (premultiplied BGRA)"""
    a = np.array(im.convert("RGBA"), dtype=np.uint16)
    al = a[..., 3:4]
    pm = (a[..., :3] * al // 255).astype(np.uint8)
    bgra = np.dstack([pm[..., 2], pm[..., 1], pm[..., 0], a[..., 3].astype(np.uint8)])
    h, w = bgra.shape[:2]
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = bytearray(stride * h)
    arr = np.frombuffer(buf, np.uint8).reshape(h, stride)
    arr[:, :w * 4] = bgra.reshape(h, w * 4)
    s = cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, w, h, stride)
    s._buf = buf
    return s


# ───────────── el çizimi yollar ─────────────
def titrek(pts, amp=2.2, seed=0, adim=10):
    """noktaları sıklaştır + hafif el titremesi (düşük frekanslı)"""
    r = random.Random(seed)
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / adim))
        for k in range(n):
            u = k / n
            out.append([x0 + (x1 - x0) * u, y0 + (y1 - y0) * u])
    out.append(list(pts[-1]))
    out = np.array(out, np.float32)
    if amp > 0 and len(out) > 4:
        nz = np.array([[r.gauss(0, 1), r.gauss(0, 1)] for _ in range(len(out))], np.float32)
        k = max(3, len(out) // 6) | 1
        nz = cv2.GaussianBlur(nz.reshape(-1, 1, 2), (1, k), 0).reshape(-1, 2)
        nz /= (np.abs(nz).max() + 1e-6)
        out += nz * amp
    return out


def egri(a, b, bukum=0.2, n=48):
    (x0, y0), (x1, y1) = a, b
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = -(y1 - y0), (x1 - x0)
    cx, cy = mx + nx * bukum, my + ny * bukum
    t = np.linspace(0, 1, n)[:, None]
    return ((1 - t) ** 2 * np.array([x0, y0]) + 2 * (1 - t) * t * np.array([cx, cy]) + t ** 2 * np.array([x1, y1])).astype(np.float32)


def elips(cx, cy, rx, ry, tur=1.12, bas=-2.3, n=110):
    a = bas + np.linspace(0, 2 * math.pi * tur, n)
    sp = 1 + 0.06 * np.sin(np.linspace(0, math.pi, n))   # sonda hafif dışa kayar (elle çizilmiş)
    return np.stack([cx + rx * sp * np.cos(a), cy + ry * sp * np.sin(a)], 1).astype(np.float32)


def kume(x0, x1, y, yon=1, h=26):
    """süslü parantez (yatay): yon=1 uç aşağı, -1 uç yukarı"""
    m = (x0 + x1) / 2
    return np.array([[x0, y - yon * h * 0.2], [x0 + 12, y + yon * h * 0.25], [m - 14, y + yon * h * 0.3],
                     [m, y + yon * h], [m + 14, y + yon * h * 0.3], [x1 - 12, y + yon * h * 0.25], [x1, y - yon * h * 0.2]], np.float32)


def kismi_yol(ctx, pts, p):
    """yolun baştan p (0-1) kadarını çiz"""
    if p <= 0 or len(pts) < 2:
        return None
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    L = d[-1] * min(p, 1)
    k = int(np.searchsorted(d, L))
    ctx.move_to(*pts[0])
    for q in pts[1:k]:
        ctx.line_to(*q)
    if k < len(pts):
        seg = d[k] - d[k - 1]
        u = (L - d[k - 1]) / seg if seg > 0 else 1
        q = pts[k - 1] + (pts[k] - pts[k - 1]) * u
        ctx.line_to(*q)
        return q, pts[k] - pts[k - 1]
    return pts[-1], pts[-1] - pts[-2]


def ok_basi(ctx, uc, yon, boy=30, p=1.0):
    a = math.atan2(yon[1], yon[0])
    for s in (+1, -1):
        b = a + math.pi + s * 0.55
        e = (uc[0] + boy * p * math.cos(b), uc[1] + boy * p * math.sin(b))
        ctx.move_to(*uc); ctx.line_to(*e)


# ───────────── çıkartma kütüphanesi ─────────────
# Her çıkartma 300×300 kutuda ilkel şekiller listesi: renkli modda dolgu + koyu kontur, çizgi modunda sadece kontur.
YESIL_P, YESIL_K = (126, 196, 120), (59, 140, 72)
ALTIN, ALTIN_K = (246, 196, 70), (214, 150, 30)
PEMBE, KAHVE, GRI_A, LAC = (244, 160, 180), (170, 110, 70), (214, 218, 224), (90, 110, 190)


def _s(*ops):
    return list(ops)


CIKARTMA = {
    "para": _s(("rrect", 40, 95, 230, 120, 14, YESIL_P, -8), ("rrect", 30, 115, 230, 120, 14, YESIL_P, 0),
               ("circle", 145, 175, 36, (200, 235, 190)), ("text", 145, 176, "₺", 52, YESIL_K)),
    "madeni_para": _s(*[("ellipse", 150, 230 - 34 * i, 95, 34, ALTIN) for i in range(4)],
                      ("text", 150, 128, "₺", 40, ALTIN_K)),
    "kumbara": _s(("ellipse", 150, 160, 110, 85, PEMBE), ("circle", 245, 150, 28, PEMBE), ("rect", 95, 225, 26, 40, PEMBE),
                  ("rect", 180, 225, 26, 40, PEMBE), ("rect", 125, 72, 60, 12, (120, 70, 80)), ("dot", 115, 140, 8),
                  ("circle", 150, 40, 26, ALTIN)),
    "banka": _s(("poly", [(30, 105), (150, 35), (270, 105)], GRI_A), ("rect", 40, 105, 220, 22, GRI_A),
                *[("rect", 58 + 52 * i, 135, 26, 105, GRI_A) for i in range(4)], ("rect", 30, 245, 240, 26, GRI_A)),
    "grafik_yukari": _s(("rect", 50, 190, 40, 70, YESIL_P), ("rect", 115, 150, 40, 110, YESIL_P),
                        ("rect", 180, 100, 40, 160, YESIL_P), ("line", [(40, 150), (110, 110), (160, 125), (255, 45)], YESIL_K, 9),
                        ("line", [(215, 45), (255, 45), (255, 85)], YESIL_K, 9)),
    "grafik_asagi": _s(("rect", 50, 100, 40, 160, (240, 150, 140)), ("rect", 115, 150, 40, 110, (240, 150, 140)),
                       ("rect", 180, 190, 40, 70, (240, 150, 140)), ("line", [(40, 60), (110, 110), (160, 95), (255, 190)], (214, 64, 58), 9),
                       ("line", [(215, 190), (255, 190), (255, 150)], (214, 64, 58), 9)),
    "cuzdan": _s(("rrect", 35, 85, 230, 160, 22, (190, 130, 85), 0), ("rrect", 175, 130, 95, 65, 14, (160, 100, 60), 0),
                 ("dot", 205, 162, 9), ("rrect", 55, 60, 150, 40, 8, YESIL_P, -6)),
    "kart": _s(("rrect", 30, 80, 240, 150, 18, LAC, 0), ("rect", 30, 115, 240, 26, (50, 60, 90)),
               ("rrect", 55, 165, 45, 32, 6, ALTIN, 0)),
    "ev": _s(("poly", [(35, 140), (150, 45), (265, 140)], (230, 110, 90)), ("rect", 65, 140, 170, 125, (245, 225, 190)),
             ("rect", 130, 190, 42, 75, KAHVE), ("rect", 80, 160, 35, 30, (170, 210, 240)), ("rect", 190, 160, 35, 30, (170, 210, 240))),
    "altin": _s(("poly", [(60, 230), (95, 150), (205, 150), (240, 230)], ALTIN),
                ("poly", [(110, 150), (135, 85), (215, 85), (235, 150)], (250, 215, 110))),
    "hesap_makinesi": _s(("rrect", 70, 35, 160, 235, 18, (90, 98, 110), 0), ("rect", 90, 55, 120, 45, (200, 230, 200)),
                         *[("rrect", 92 + 40 * (i % 3), 118 + 38 * (i // 3), 30, 28, 5, (235, 235, 235), 0) for i in range(12)]),
    "takvim": _s(("rrect", 45, 60, 210, 200, 16, (255, 255, 255), 0), ("rect", 45, 60, 210, 50, (214, 64, 58)),
                 ("rect", 85, 40, 14, 40, (60, 60, 64)), ("rect", 200, 40, 14, 40, (60, 60, 64)), ("text", 150, 180, "31", 82, (42, 42, 46))),
    "kilit": _s(("arc", 150, 130, 55, 18), ("rrect", 65, 125, 170, 135, 18, ALTIN, 0), ("dot", 150, 185, 14), ("rect", 145, 190, 10, 35, (60, 60, 64))),
    "ampul": _s(("circle", 150, 120, 78, (255, 228, 120)), ("rect", 118, 195, 64, 50, GRI_A), ("line", [(122, 215), (178, 215)], (60, 60, 64), 5),
                ("line", [(150, 20), (150, 0)], ALTIN_K, 8), ("line", [(60, 60), (45, 45)], ALTIN_K, 8), ("line", [(240, 60), (255, 45)], ALTIN_K, 8)),
    "uyari": _s(("poly", [(150, 35), (270, 255), (30, 255)], (250, 205, 70)), ("rect", 141, 105, 18, 85, (42, 42, 46)), ("dot", 150, 220, 12)),
    "hedef": _s(("circle", 150, 150, 115, (240, 110, 100)), ("circle", 150, 150, 78, (255, 255, 255)), ("circle", 150, 150, 42, (240, 110, 100)),
                ("line", [(150, 150), (265, 35)], (42, 42, 46), 9)),
    "kum_saati": _s(("rect", 70, 30, 160, 22, KAHVE), ("rect", 70, 248, 160, 22, KAHVE),
                    ("poly", [(90, 52), (210, 52), (155, 150), (210, 248), (90, 248), (145, 150)], (210, 235, 250)),
                    ("poly", [(115, 248), (185, 248), (150, 200)], ALTIN)),
    "fabrika": _s(("poly", [(30, 265), (30, 150), (95, 110), (95, 150), (160, 110), (160, 150), (270, 150), (270, 265)], GRI_A),
                  ("rect", 205, 60, 35, 90, (180, 185, 195)), ("rect", 60, 190, 40, 35, (170, 210, 240)), ("rect", 140, 190, 40, 35, (170, 210, 240))),
    "kisi": _s(("circle", 150, 100, 55, (250, 225, 200)), ("poly", [(60, 270), (75, 185), (150, 165), (225, 185), (240, 270)], LAC)),
    "kisiler": _s(("circle", 95, 115, 40, (250, 225, 200)), ("poly", [(30, 260), (42, 190), (95, 172), (148, 190), (160, 260)], (150, 160, 200)),
                  ("circle", 205, 115, 40, (250, 225, 200)), ("poly", [(140, 260), (152, 190), (205, 172), (258, 190), (270, 260)], (150, 160, 200)),
                  ("circle", 150, 130, 46, (250, 225, 200)), ("poly", [(75, 275), (88, 200), (150, 180), (212, 200), (225, 275)], LAC)),
    "soru": _s(("rrect", 40, 40, 220, 170, 40, (255, 255, 255), 0), ("poly", [(90, 205), (80, 265), (140, 205)], (255, 255, 255)),
               ("text", 150, 128, "?", 120, (44, 62, 140))),
    "fatura": _s(("poly", [(70, 30), (230, 30), (230, 270), (210, 255), (190, 270), (170, 255), (150, 270), (130, 255), (110, 270), (90, 255), (70, 270)], (255, 255, 255)),
                 *[("line", [(95, 75 + 34 * i), (205 - (30 if i % 2 else 0), 75 + 34 * i)], (150, 150, 155), 6) for i in range(5)]),
    "zarf": _s(("rect", 35, 80, 230, 150, (245, 225, 195)), ("line", [(35, 80), (150, 165), (265, 80)], (42, 42, 46), 7)),
    "dolar": _s(("rrect", 40, 95, 230, 120, 14, (170, 205, 160), -8), ("rrect", 30, 115, 230, 120, 14, (170, 205, 160), 0),
                ("circle", 145, 175, 36, (220, 240, 210)), ("text", 145, 176, "$", 52, YESIL_K)),
    "tik": _s(("line", [(55, 160), (120, 225), (250, 70)], (59, 140, 72), 26)),
    "carpi": _s(("line", [(65, 65), (235, 235)], (214, 64, 58), 26), ("line", [(235, 65), (65, 235)], (214, 64, 58), 26)),
}


def _tr(f):
    """çizgi modunda kalınlık"""
    return f


def cikartma_ciz(ctx, ad, mod="renkli", rgb=None, kal=7):
    ops = CIKARTMA[ad]
    ink = (42, 42, 46)
    for op in ops:
        k = op[0]
        if k in ("line",):
            pts, col, lw = op[1], op[2], op[3]
            ctx.set_line_width(lw if mod == "renkli" else max(kal, lw * 0.8))
            ctx.set_source_rgba(*c4(col if mod == "renkli" else rgb))
            ctx.move_to(*pts[0])
            for q in pts[1:]:
                ctx.line_to(*q)
            ctx.stroke(); continue
        if k == "text":
            _, x, y, t, sz, col = op
            ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            ctx.set_font_size(sz)
            xb, yb, ew, eh = ctx.text_extents(t)[:4]
            ctx.move_to(x - ew / 2 - xb, y - eh / 2 - yb)
            ctx.set_source_rgba(*c4(col if mod == "renkli" else rgb)); ctx.show_text(t); continue
        if k == "dot":
            _, x, y, r = op
            ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgba(*c4(ink if mod == "renkli" else rgb)); ctx.fill(); continue
        if k == "arc":
            _, x, y, r, lw = op
            ctx.new_path(); ctx.arc(x, y, r, math.pi, 2 * math.pi)
            ctx.set_line_width(lw); ctx.set_source_rgba(*c4((120, 125, 135) if mod == "renkli" else rgb)); ctx.stroke(); continue
        ctx.new_path()
        if k == "rect":
            _, x, y, w, h, col = op; ctx.rectangle(x, y, w, h)
        elif k == "rrect":
            _, x, y, w, h, r, col, rot = op
            ctx.save(); ctx.translate(x + w / 2, y + h / 2); ctx.rotate(math.radians(rot)); ctx.translate(-w / 2, -h / 2)
            ctx.new_sub_path()
            ctx.arc(w - r, r, r, -math.pi / 2, 0); ctx.arc(w - r, h - r, r, 0, math.pi / 2)
            ctx.arc(r, h - r, r, math.pi / 2, math.pi); ctx.arc(r, r, r, math.pi, 1.5 * math.pi); ctx.close_path()
            ctx.restore()
        elif k == "circle":
            _, x, y, r, col = op; ctx.arc(x, y, r, 0, 2 * math.pi)
        elif k == "ellipse":
            _, x, y, rx, ry, col = op
            ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()
        elif k == "poly":
            _, pts, col = op
            ctx.move_to(*pts[0])
            for q in pts[1:]:
                ctx.line_to(*q)
            ctx.close_path()
        if mod == "renkli":
            ctx.set_source_rgba(*c4(col)); ctx.fill_preserve()
            ctx.set_source_rgba(*c4(ink)); ctx.set_line_width(6); ctx.stroke()
        else:
            ctx.set_source_rgba(*c4(rgb)); ctx.set_line_width(kal); ctx.stroke()


def _beyaz_kenar(rgba: np.ndarray, kenar=14, golge=True):
    """RGBA uint8 (düz) → beyaz çıkartma kenarı + yumuşak gölge"""
    a = rgba[..., 3]
    pad = kenar + 30
    a2 = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT)
    rgb2 = cv2.copyMakeBorder(rgba[..., :3], pad, pad, pad, pad, cv2.BORDER_CONSTANT)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * kenar + 1, 2 * kenar + 1))
    edge = cv2.GaussianBlur(cv2.dilate(a2, k), (0, 0), 1.0).astype(np.float32) / 255
    fa = a2.astype(np.float32) / 255
    out_rgb = rgb2.astype(np.float32) * fa[..., None] + 255 * (1 - fa[..., None])
    out_a = np.maximum(edge, fa)
    if golge:
        sh = cv2.GaussianBlur(np.roll(np.roll(edge, 8, 0), 4, 1), (0, 0), 7) * 0.28
        oa = out_a + sh * (1 - out_a)
        out_rgb = (out_rgb * out_a[..., None] + 30 * sh[..., None] * (1 - out_a[..., None])) / np.maximum(oa[..., None], 1e-4)
        out_a = oa
    return np.dstack([np.clip(out_rgb, 0, 255), out_a * 255]).astype(np.uint8)


@lru_cache(maxsize=128)
def cikartma_sprite(ad, boyut=220, mod="renkli", rgb=(44, 62, 140), kenar=14):
    """çıkartma → RGBA PIL (renkli: beyaz kenarlı + gölgeli; çizgi: sadece kalem çizgisi)"""
    S = 300
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S + 40, S + 40)
    ctx = cairo.Context(surf); ctx.translate(20, 20)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    cikartma_ciz(ctx, ad, mod, rgb)
    buf = np.ndarray((S + 40, S + 40, 4), np.uint8, surf.get_data()).copy()
    al = buf[..., 3:4].astype(np.float32)
    rgb_ = np.where(al > 0, buf[..., [2, 1, 0]].astype(np.float32) * 255 / np.maximum(al, 1), 0)
    im = np.dstack([rgb_, al]).astype(np.uint8)
    sc = boyut / S
    im = cv2.resize(im, (int((S + 40) * sc), int((S + 40) * sc)), interpolation=cv2.INTER_AREA)
    if mod == "renkli":
        im = _beyaz_kenar(im, max(6, int(kenar * sc * 1.6)))
    return Image.fromarray(im, "RGBA")


def _arka_plan_sil(rgb: np.ndarray, tol=22):
    """düz açık zeminli (beyaz/gri) fotoğraf: kenarlardan taşan zemin rengini sil → alfa 0-255"""
    h, w = rgb.shape[:2]
    m = np.zeros((h + 2, w + 2), np.uint8)
    img = rgb.copy()
    for (x, y) in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
        if m[y + 1, x + 1] == 0 and rgb[y, x].mean() > 180:
            cv2.floodFill(img, m, (x, y), 0, (tol,) * 3, (tol,) * 3, cv2.FLOODFILL_MASK_ONLY | (255 << 8) | 8)
    bg = m[1:-1, 1:-1] > 0
    a = np.where(bg, 0, 255).astype(np.uint8)
    a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    return cv2.GaussianBlur(a, (0, 0), 0.8)


@lru_cache(maxsize=64)
def foto_sprite(path, boyut=240, kenar=14):
    """fotoğraf → beyaz kenarlı, gölgeli çıkartma (referanstaki gerçek nesne çıkartmaları gibi).
    Şeffaf PNG'de kendi alfası kullanılır; değilse düz açık zemin silinir (Pixabay'de 'isolated/transparent' seç)."""
    im = Image.open(path).convert("RGBA")
    a = np.array(im)
    if a[..., 3].min() > 250:
        a[..., 3] = _arka_plan_sil(a[..., :3])
    ys, xs = np.where(a[..., 3] > 20)
    if len(xs):
        a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = a.shape[:2]
    sc = boyut / max(h, w)
    a = cv2.resize(a, (max(2, int(w * sc)), max(2, int(h * sc))), interpolation=cv2.INTER_AREA)
    a[..., :3] = np.where(a[..., 3:4] > 0, a[..., :3], 255)
    pad = 4
    a = cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(255, 255, 255, 0))
    return Image.fromarray(_beyaz_kenar(a, kenar), "RGBA")


def resim_sprite(path, genislik=420, kenar=10, golge=True, yuvarlak=0):
    """ekran görüntüsü / görsel → beyaz çerçeveli, gölgeli kart (RGBA PIL)"""
    im = Image.open(path).convert("RGBA")
    h = int(im.height * genislik / im.width)
    im = im.resize((genislik, h), Image.LANCZOS)
    a = np.array(im)
    if yuvarlak:
        m = np.zeros((h, genislik), np.uint8)
        cv2.rectangle(m, (0, 0), (genislik - 1, h - 1), 255, -1)
        a[..., 3] = np.minimum(a[..., 3], m)
    p = kenar + 28
    out = np.zeros((h + 2 * p, genislik + 2 * p, 4), np.float32)
    if golge:
        sh = np.zeros(out.shape[:2], np.float32)
        sh[p - kenar + 10:p + h + kenar + 10, p - kenar + 5:p + genislik + kenar + 5] = 1
        sh = cv2.GaussianBlur(sh, (0, 0), 9) * 0.32
        out[..., 3] = sh * 255
    out[p - kenar:p + h + kenar, p - kenar:p + genislik + kenar, :3] = 255
    out[p - kenar:p + h + kenar, p - kenar:p + genislik + kenar, 3] = 255
    fa = a[..., 3:4].astype(np.float32) / 255
    reg = out[p:p + h, p:p + genislik]
    reg[..., :3] = a[..., :3] * fa + reg[..., :3] * (1 - fa)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


# ───────────── kalem sesi ─────────────
@lru_cache(maxsize=1)
def ses_havuzu():
    def rd(p):
        with wave.open(str(p)) as w:
            return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32767
    K = SFX / "kalem"
    hv = {"yazi": [rd(p) for p in sorted(K.glob("yazi_*.wav"))], "cizik": [rd(p) for p in sorted(K.glob("cizik_*.wav"))],
          "daire": [rd(K / "daire.wav")], "cevir": [rd(p) for p in sorted(K.glob("kagit_cevir_*.wav"))],
          "kay": [rd(K / "kagit_kay.wav")]}
    pop = SFX / "pop.wav"
    hv["pop"] = [rd(pop)] if pop.exists() else hv["cizik"][:1]
    return hv


class SesIzi:
    """tahta segmentinin kalem/kâğıt ses izi (mono 48k). Öğeler olay ekler, sonunda wav yazılır."""

    def __init__(self, dur, seed=7):
        self.x = np.zeros(int((dur + 1.0) * SR), np.float32)
        self.r = random.Random(seed)
        self.hv = ses_havuzu()

    def _koy(self, t, s, g=1.0, maxd=None):
        if maxd is not None and len(s) > maxd * SR:
            n = int(maxd * SR); s = s[:n].copy(); f = min(n, int(0.03 * SR)); s[-f:] *= np.linspace(1, 0, f)
        i = int(t * SR)
        if i < 0 or i >= len(self.x):
            return
        j = min(len(self.x), i + len(s))
        self.x[i:j] += s[:j - i] * g

    def yaz(self, t, dur, g=1.0, havuz="yazi"):
        """dur saniye boyunca gerçek kalem darbelerini ardı ardına diz (yazının açılma süresiyle eşleşir)"""
        p = self.hv[havuz]; tt = t
        while tt < t + dur - 0.05:
            s = p[self.r.randrange(len(p))]
            kalan = t + dur - tt
            self._koy(tt, s, g * 10 ** (self.r.uniform(-2.5, 1.5) / 20), maxd=kalan + 0.04)
            tt += len(s) / SR * self.r.uniform(0.75, 0.95) + self.r.uniform(0.01, 0.05)

    def cizgi(self, t, dur, g=1.0):
        """tek uzun darbe (ok/çizgi): en uzun darbelerden biri, süreye göre kırpılır"""
        p = sorted(self.hv["yazi"] + self.hv["cizik"], key=len)[-12:]
        self._koy(t, p[self.r.randrange(len(p))], g, maxd=max(0.12, dur + 0.04))

    def tik(self, t, n=2, g=0.8):
        p = sorted(self.hv["cizik"] + self.hv["yazi"], key=len)[:20]
        for k in range(n):
            self._koy(t + k * self.r.uniform(0.06, 0.1), p[self.r.randrange(len(p))], g, maxd=0.12)

    def tek(self, t, havuz, g=1.0, maxd=None):
        p = self.hv[havuz]
        self._koy(t, p[self.r.randrange(len(p))], g, maxd)

    def yazdir(self, path):
        x = np.clip(self.x, -1, 1)
        with wave.open(str(path), "w") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())


# ───────────── katalog ─────────────
def katalog(out):
    names = list(CIKARTMA)
    cols = 6
    cw, ch = 300, 330
    rows = (len(names) + cols - 1) // cols
    im = Image.fromarray(kagit()[: rows * ch * 2 + 40, : cols * cw]).convert("RGBA")
    im = im.resize((cols * cw, rows * ch * 2 + 40))
    d = ImageDraw.Draw(im)
    f = font("el", 34)
    for i, n in enumerate(names):
        x, y = (i % cols) * cw, (i // cols) * ch
        s = cikartma_sprite(n, 200)
        im.alpha_composite(s, (x + (cw - s.width) // 2, y + 10))
        d.text((x + cw / 2, y + ch - 40), n, font=f, fill=(42, 42, 46), anchor="ms")
    y0 = rows * ch + 20
    d.text((20, y0), "çizgi modu (ikon) — kalemle çizilir", font=font("kalem", 44), fill=KALEM["lacivert"])
    cols_r = ["lacivert", "kirmizi", "yesil", "turuncu"]
    for i, n in enumerate(names):
        x, y = (i % cols) * cw, y0 + 60 + (i // cols) * (ch - 40)
        s = cikartma_sprite(n, 170, "cizgi", KALEM[cols_r[i % 4]])
        im.alpha_composite(s, (x + (cw - s.width) // 2, y))
    im.convert("RGB").save(out, quality=88)
    print(out)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "katalog":
        katalog(sys.argv[2] if len(sys.argv) > 2 else "katalog.jpg")
    elif len(sys.argv) > 1 and sys.argv[1] == "liste":
        print(" ".join(CIKARTMA))
    else:
        print(__doc__)
