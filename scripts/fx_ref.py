"""Referans efektleri (01.12.2026): elifnurozdemir.co "Bu videoyu Claude editledi" Reels'inden Semih'in işine yarar bulduğu iki efekt.
BorsaSemih diliyle (petrol tema, tamamı büyük harf yok) uyarlandı. fx.py'ye kayıtlı (fx.py import eder).

  pills          hap etiketler: beyaz yuvarlak "hap"lar sırayla patlayarak gelir, hafif eğik, üst üste binebilir
                 (sıralı deneme/sayma anları: "1. deneme, 2. deneme, olmadı" · "THYAO, ASELS, BIMAS" · "faiz, enflasyon, kur")
  sticker_word   çıkartma + dev yazı: oda tek renk zemine döner, zeminde dev kelime satırları (dolu / içi boş),
                 konuşan beyaz çıkartma kenarlı önde. Zirve kelime için gömülü kelimenin (§4c) "dergi" hali.
"""
from __future__ import annotations

import math
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

from fx import (fx, Base, font, text_img, rounded, with_shadow, over, ramp, out3, back, hexrgb, blend)

INK = (20, 26, 28)


def pill_img(text, size=62, fill=(255, 255, 255), ink=INK, acc=None):
    t = text_img(text, font("black", size), ink, acc=acc)
    w, h = t.width + int(size * 0.95), int(size * 1.55)
    p = rounded(w, h, h // 2, fill + (255,))
    p.alpha_composite(t, ((w - t.width) // 2, (h - t.height) // 2 + 2))
    sh, pad = with_shadow(p, blur=18, off=(0, 10), op=0.35)
    return sh


@fx("pills", "Hap etiketler: beyaz yuvarlak haplar `at` anlarında sırayla patlayarak gelir (hafif eğik, üst üste binebilir). "
             "Sıralı sayma/deneme anları için. Alanlar: items [{text, x, y, rot}] (x,y merkez; *kelime* = vurgu), at [sn...], "
             "size (62), dim (0.0-0.3 video karartma), exit ('pop'|'fade'). Yüz bölgesine koyma; göğüs/omuz hizası ya da baş üstü.")
class Pills(Base):
    def setup(self):
        items = self.g("items") or [{"text": "1. deneme"}, {"text": "2. deneme"}, {"text": "olmadı"}]
        n = len(items)
        at = list(self.g("at") or [0.15 + 0.35 * k for k in range(n)])
        size = int(self.g("size", 62))
        self.items = []
        for k, it in enumerate(items):
            x = float(it.get("x", self.W * (0.30 + 0.40 * (k % 2))))
            y = float(it.get("y", self.H * 0.62 + 70 * k))
            rot = float(it.get("rot", (-6, 5, -3, 7)[k % 4]))
            img = pill_img(it.get("text", ""), size, acc=self.acc_card)
            self.items.append((img, x, y, rot, float(at[k] if k < len(at) else at[-1] + 0.35)))
        self.dim = float(self.g("dim", 0.0))

    def frame(self, i, t, img, m):
        fo = 1 - ramp(t, self.dur - 0.25, 0.25)
        out = img * (1 - self.dim * out3(ramp(t, 0, 0.3)) * fo) if self.dim else img.copy()
        for pimg, x, y, rot, t0 in self.items:
            if t < t0:
                continue
            q = back(ramp(t, t0, 0.22), 2.6)
            s = max(0.01, min(1.08, q)) if self.g("exit", "pop") != "pop" else max(0.01, q * (0.25 + 0.75 * fo))
            over(out, pimg, x, y - 18 * (1 - min(1, q)), min(1, ramp(t, t0, 0.08)) * fo, s, rot, anchor="c")
        return out


@fx("sticker_word", "Çıkartma + dev yazı: oda tek renk zemine döner (petrol), zeminde dev kelime satırları (dolu / içi boş sırayla, "
                    "yavaşça kayar), konuşan beyaz çıkartma kenarlı ve gölgeli önde. Zirve kelime için (Reels'te en fazla 1, gömülü "
                    "kelimeyle aynı videoda kullanma). Alanlar: word ('Bileşik'), bg (tema accent), rows (5), border (16 px), "
                    "speed (60 px/sn), in (0.35)")
class StickerWord(Base):
    NEEDS_MASK = True

    def setup(self):
        W, H = self.W, self.H
        self.bg = hexrgb(self.g("bg", self.C["accent"]))
        word = str(self.g("word", "Bileşik"))
        rows = int(self.g("rows", 5))
        fsz = int(H / rows * 0.82)
        f = font("black", fsz)
        lt = tuple(min(255, int(c * 0.55 + 255 * 0.45)) for c in self.bg)
        self.rows = []
        for r in range(rows):
            line = ("  ".join([word] * 4))
            tw = int(f.getlength(line)) + 40
            im = Image.new("RGBA", (tw, int(fsz * 1.2)), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            if r % 2 == 0:
                d.text((20, 0), line, font=f, fill=lt + (255,))
            else:
                d.text((20, 0), line, font=f, fill=(0, 0, 0, 0), stroke_width=5, stroke_fill=lt + (255,))
            self.rows.append((im, r * H / rows - fsz * 0.08, (1 if r % 2 else -1)))
        b = int(self.g("border", 16))
        self.k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * b + 1, 2 * b + 1))
        self.spd = float(self.g("speed", 60))
        self.tin = float(self.g("in", 0.35))

    def frame(self, i, t, img, m):
        W, H = self.W, self.H
        p = out3(ramp(t, 0, self.tin))
        fo = 1 - ramp(t, self.dur - 0.3, 0.3)
        bgim = np.ones_like(img) * np.array(self.bg, np.float32)
        for im, y, dirn in self.rows:
            x = -((t * self.spd) % (im.width / 4)) if dirn < 0 else -(im.width / 4) + (t * self.spd) % (im.width / 4)
            over(bgim, im, x, y)
        mb = (m > 0.5).astype(np.uint8)
        dil = cv2.GaussianBlur(cv2.dilate(mb, self.k).astype(np.float32), (0, 0), 1.2)
        g = cv2.GaussianBlur(dil, (0, 0), 14)
        sh = np.zeros_like(g); sh[16:] = g[:-16]; sh *= 0.35  # aşağı kaydır, sarmalama yok (alttaki gövde üstte gölge yapmasın)
        out = bgim * (1 - sh[..., None])
        out = blend(out, np.full_like(out, 255), dil)
        out = blend(out, img, m)
        # giriş: zemin aşağıdan yukarı silinerek gelir, çıkışta yumuşak geri döner
        yy = np.linspace(1, 0, H, dtype=np.float32)[:, None]
        reveal = np.clip((p * 1.25 - yy) / 0.25, 0, 1) * fo
        return blend(img, out, np.repeat(reveal, W, 1))
