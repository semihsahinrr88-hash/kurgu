"""STÜDYO 2 — TAHTA motoru (18.12.2026, Semih'in referansı: burcus.universe "defter/tahta anlatım").

Bir kurgu aralığını alır; konuşanı arka plandan ayırır (kesit.py), krem kâğıda beyaz çıkartma kenarlı olarak sağ
alta küçültür ve üstteki boş alana anlatımı KELİMEYLE SENKRON çizer: keçeli kalem yazısı, el yazısı not, ok, kutu,
daire, süslü parantez, çıkartma, kalem ikonu, iğnelenmiş ekran görüntüsü, siyah grafik kartı, parçalı çubuk, pasta.
Her öğe kendi kalem/kâğıt sesini üretir (gerçek kalem kayıtları, CC0 — sfx/kalem/). Çıktı fx.py gibi OPAK mp4
(aralığın yerine geçer) + `<çıktı>.sfx.wav` ses izi + `<çıktı>.sfx.json` (birleştirme cue'su).

  python3 tahta.py spec.json --base edit/base_t.mp4 --at 12.40 --dur 28.0 -o edit/s2/tahta1.mp4
  python3 tahta.py spec.json --in seg.mp4 -o out.mp4
  python3 tahta.py spec.json --base ... --at .. --dur .. --still 3.2,8,15 -o edit/s2/tahta1_kare.jpg   # kare sayfası (storyboard)
  python3 tahta.py denetle spec.json --dur 28 --alt 835         # çakışma, taşma, güvenli alan, durgun saniyeler (render'dan ÖNCE)
  python3 tahta.py kelimeler <edit_dir> --at 12.4 --dur 28      # o aralıktaki kelimeler + segment-içi zamanları (t yazmak için)

Spec:
{"mod": "tahta" | "video",          # tahta: kâğıt + küçük konuşan; video: konuşan tam ekran, öğeler üstte (hook/kapanış)
 "giris": "kucul" | "kesme", "cikis": "buyu" | "kesme",
 "kisi": {"olcek": 0.6, "cene_y": 1340, "sag": true, "kenar": 16, "kontur": "murekkep", "koltuk_sil": false},   # boşsa yüzden otomatik
 "ogeler": [ {"tip": "yazi", "t": 1.2, "metin": "100 TL", "x": 540, "y": 520, "boy": 120, "renk": "kirmizi"}, ... ]}
Öğe tipleri (koordinatlar 1080×1920 çıktı pikseli, t = segment başından saniye):
  yazi   metin, x, y, boy(96), renk, hiza(m|l|r), sure, fosfor(renk), fosfor_t, alti(renk|true), ustu_t (üstünü çiz), daire_t, kontur
  not    yazi ile aynı, el yazısı (Caveat), boy 44, renk murekkep
  ok     bas[x,y], uc[x,y], bukum(0.2), renk, kalinlik(6), sure(0.35)
  cizgi  noktalar[[x,y]..], renk, kalinlik, sure
  kutu   x, y, w, h, renk, kalinlik(5), sure(0.55), dolgu(renk)
  daire  x, y, rx, ry, renk, kalinlik(6), sure(0.45)
  kume   x0, x1, y, yon(1 uç aşağı | -1 uç yukarı), renk, sure
  cikartma  ad (tahta_kit.py liste) | resim (fotoğraf: foto_cikartma.py, nesneler için ÖNCELİKLİ), x, y, boyut(200), aci
  ikon   ad, x, y, boyut(150), renk, sure(0.45)   — çıkartmanın kalemle çizilen hali
  ekran  resim (yol), x, y, w(520), aci(-2), tasi {t, x, y, w}   — KAP/haber/grafik ekran görüntüsü
  grafik x, y, w(460), h(300), baslik, deger, veri[..] | veri_dosya, isaret(index), aci, sure(1.0)
  cubuk  x, y, w, h, parcalar [{oran, renk, t, tarali}], renk(çerçeve)
  pasta  x, y, r, oran, renk, sure(0.6)
  seviye   destek/direnç kırılımı: fiyat, asama, seviye, stoplar   ·   sayac  deger → yeni (yeni_t), artı/eksi rengiyle (class docstring'leri)
  her öğe: bit = o saniyede tek başına kalkar (temizle beklemeden; konuşmayla değişen başlık satırı için)
  temizle  t  (sayfa çevir: önceki öğeler kalkar + kâğıt sesi)
Kurallar: tamamı büyük harf yok · kişi fotoğrafı yok (cikartma kisi + not isim) · logo yok (hisse kodu yaz) ·
öğe konuşanın yüzüne binmez (tahta modunda konuşan en üstte) · yeni öğe ~0.8-1.5 sn'de bir, anahtar kelimeyle.
"""
from __future__ import annotations

import argparse, json, math, subprocess, sys
from pathlib import Path

import cairocffi as cairo
import cv2
import numpy as np
from PIL import Image, ImageDraw

_B = Path(__file__).resolve().parent
sys.path.insert(0, str(_B))
from tahta_kit import (W, H, KALEM, FOSFOR, kagit, renk, c4, clamp, ramp, out3, inout, back, yazi_sprite, pil2surf,
                       titrek, egri, elips, kume, kismi_yol, ok_basi, cikartma_sprite, resim_sprite, foto_sprite, font, SesIzi, TEBESIR)

FPS = 30


# ───────────────────────────── öğeler ─────────────────────────────
class Oge:
    sure_vars = 0.4

    def __init__(self, s, i):
        self.s, self.i = s, i
        self.t0 = float(s.get("t", 0))
        self.sure = float(s.get("sure", self.sure_vars))
        self.rgb = renk(s.get("renk"), self.renk_vars)
        self.kal = float(s.get("kalinlik", 6))
        self.hazirla()

    renk_vars = "lacivert"

    def hazirla(self):
        pass

    def p(self, t, t0=None, d=None):
        return ramp(t, self.t0 if t0 is None else t0, self.sure if d is None else d)

    def ciz(self, ctx, t):
        pass

    def ses(self, iz):
        pass

    def kalem(self, ctx, a=1.0):
        ctx.set_source_rgba(*c4(self.rgb, a)); ctx.set_line_width(self.kal)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)


class Yazi(Oge):
    kind, boy_vars, renk_vars = "kalem", 96, "lacivert"

    def hazirla(self):
        s = self.s
        self.metin = str(s["metin"])
        self.boy = int(s.get("boy", self.boy_vars))
        im = yazi_sprite(self.metin, self.kind, self.boy, self.rgb, s.get("kontur"), s.get("hiza", "m"))
        self.w, self.h = im.size
        self.surf = pil2surf(im)
        hz = s.get("hiza", "m")
        self.x = float(s["x"]) - {"l": 0, "m": self.w / 2, "r": self.w}[hz]
        self.y = float(s["y"]) - self.h / 2
        n = len(self.metin.replace(" ", ""))
        if "sure" not in s:
            self.sure = clamp(0.05 * n + 0.12, 0.25, 1.2) * (0.8 if self.kind == "el" else 1.0)
        self.ek = []
        bb = (self.x + 8, self.y + 8, self.w - 16, self.h - 16)
        if s.get("alti"):
            yy = bb[1] + bb[3] + 6
            self.ek.append(Cizgi({"t": s.get("alti_t", self.t0 + self.sure + 0.05), "noktalar": [[bb[0] - 4, yy], [bb[0] + bb[2] + 6, yy - 3]],
                                  "renk": s["alti"] if isinstance(s["alti"], str) else s.get("renk"), "kalinlik": max(4, self.boy / 18), "sure": 0.25}, -1))
        if s.get("ustu_t") is not None:
            yy = bb[1] + bb[3] * 0.55
            self.ek.append(Cizgi({"t": s["ustu_t"], "noktalar": [[bb[0] - 8, yy + 4], [bb[0] + bb[2] + 8, yy - 4]],
                                  "renk": s.get("ustu_renk", "kirmizi"), "kalinlik": max(5, self.boy / 14), "sure": 0.25}, -1))
        if s.get("daire_t") is not None:
            self.ek.append(Daire({"t": s["daire_t"], "x": bb[0] + bb[2] / 2, "y": bb[1] + bb[3] / 2, "rx": bb[2] / 2 + 26,
                                  "ry": bb[3] / 2 + 22, "renk": s.get("daire_renk", "kirmizi")}, -1))
        if TEBESIR and s.get("fosfor"):   # kara tahtada fosfor yerine tebeşirle alt çizgi (referans görsel, 19.12)
            yy = bb[1] + bb[3] + 8
            self.ek.append(Cizgi({"t": s.get("fosfor_t", self.t0 + self.sure), "noktalar": [[bb[0] - 6, yy + 2], [bb[0] + bb[2] * 0.5, yy - 3], [bb[0] + bb[2] + 8, yy + 1]],
                                  "renk": "sari" if s["fosfor"] in ("sari", True) else s["fosfor"], "kalinlik": max(4, self.boy / 16), "sure": 0.3}, -1))
            s = dict(s); s.pop("fosfor")
        self.fos = FOSFOR.get(s["fosfor"], FOSFOR["sari"]) if s.get("fosfor") else None
        self.fos_t = float(s.get("fosfor_t", self.t0))

    def ciz(self, ctx, t):
        if self.fos and t >= self.fos_t:
            q = out3(ramp(t, self.fos_t, 0.3))
            x0, y0 = self.x + 4, self.y + self.h * 0.38
            ctx.save(); ctx.rectangle(x0, y0 - 4, (self.w - 8) * q, self.h * 0.5 + 8); ctx.clip()
            ctx.set_source_rgba(*c4(self.fos, 0.85))
            ctx.move_to(x0, y0); ctx.line_to(x0 + self.w - 8, y0 - 3); ctx.line_to(x0 + self.w - 6, y0 + self.h * 0.5)
            ctx.line_to(x0 - 2, y0 + self.h * 0.5 + 3); ctx.close_path(); ctx.fill(); ctx.restore()
        if t >= self.t0:
            q = ramp(t, self.t0, self.sure)
            q = 0.9 * q + 0.1 * out3(q)
            ctx.save(); ctx.rectangle(self.x, self.y - 10, self.w * q + 2, self.h + 20); ctx.clip()
            ctx.set_source_surface(self.surf, self.x, self.y); ctx.paint(); ctx.restore()
        for e in self.ek:
            e.ciz(ctx, t)

    def ses(self, iz):
        iz.yaz(self.t0, self.sure, 0.55 if self.kind == "el" else 1.0)
        if self.fos:
            iz.cizgi(self.fos_t, 0.3, 0.5)
        for e in self.ek:
            e.ses(iz)


class Not(Yazi):
    kind, boy_vars, renk_vars = "el", 44, "murekkep"


class Ok(Oge):
    sure_vars = 0.35

    def hazirla(self):
        a, b = self.s["bas"], self.s["uc"]
        self.pts = titrek(egri(a, b, float(self.s.get("bukum", 0.2))), 1.6, self.i)
        self.boy = float(self.s.get("bas_boyu", 26 + self.kal * 1.5))

    def ciz(self, ctx, t):
        q = self.p(t)
        if q <= 0:
            return
        self.kalem(ctx)
        r = kismi_yol(ctx, self.pts, min(1, q / 0.82))
        ctx.stroke()
        if q > 0.82 and r:
            ok_basi(ctx, self.pts[-1], self.pts[-1] - self.pts[-4], self.boy, out3((q - 0.82) / 0.18)); ctx.stroke()

    def ses(self, iz):
        iz.cizgi(self.t0, self.sure * 0.82, 0.85); iz.tik(self.t0 + self.sure * 0.82, 1, 0.6)


class Cizgi(Oge):
    sure_vars = 0.3

    def hazirla(self):
        self.pts = titrek(np.array(self.s["noktalar"], np.float32), 1.4, self.i + 3)

    def ciz(self, ctx, t):
        q = self.p(t)
        if q <= 0:
            return
        self.kalem(ctx); kismi_yol(ctx, self.pts, out3(q)); ctx.stroke()

    def ses(self, iz):
        iz.cizgi(self.t0, self.sure, 0.8)


class Kutu(Oge):
    sure_vars, renk_vars = 0.55, "turuncu"

    def hazirla(self):
        x, y, w, h = (float(self.s[k]) for k in ("x", "y", "w", "h"))
        self.r = (x, y, w, h)
        self.kal = float(self.s.get("kalinlik", 5))
        self.pts = titrek(np.array([[x, y], [x + w, y + 2], [x + w - 2, y + h], [x + 1, y + h - 1], [x - 1, y + 14]], np.float32), 1.8, self.i)
        self.dolgu = renk(self.s["dolgu"]) if self.s.get("dolgu") else None

    def ciz(self, ctx, t):
        q = self.p(t)
        if q <= 0:
            return
        if self.dolgu:
            ctx.set_source_rgba(*c4(self.dolgu, 0.16 * out3(ramp(t, self.t0 + self.sure * 0.6, 0.3))))
            ctx.rectangle(*self.r); ctx.fill()
        self.kalem(ctx); kismi_yol(ctx, self.pts, q); ctx.stroke()

    def ses(self, iz):
        for k in range(4):
            iz.cizgi(self.t0 + k * self.sure / 4, self.sure / 4, 0.7)


class Daire(Oge):
    sure_vars, renk_vars = 0.45, "kirmizi"

    def hazirla(self):
        s = self.s
        self.pts = titrek(elips(float(s["x"]), float(s["y"]), float(s.get("rx", 80)), float(s.get("ry", s.get("rx", 80)) )), 1.5, self.i)

    def ciz(self, ctx, t):
        q = self.p(t)
        if q <= 0:
            return
        self.kalem(ctx); kismi_yol(ctx, self.pts, inout(q)); ctx.stroke()

    def ses(self, iz):
        iz.tek(self.t0, "daire", 0.9, maxd=self.sure + 0.08)


class Kume(Oge):
    sure_vars, renk_vars = 0.4, "murekkep"

    def hazirla(self):
        s = self.s
        self.kal = float(s.get("kalinlik", 5))
        self.pts = titrek(kume(float(s["x0"]), float(s["x1"]), float(s["y"]), int(s.get("yon", 1))), 1.2, self.i)

    def ciz(self, ctx, t):
        q = self.p(t)
        if q > 0:
            self.kalem(ctx); kismi_yol(ctx, self.pts, inout(q)); ctx.stroke()

    def ses(self, iz):
        iz.cizgi(self.t0, self.sure, 0.7)


class Pop(Oge):
    """sprite tabanlı öğelerin ortak 'pat diye gelme' animasyonu (+ isteğe bağlı taşınma)"""
    sure_vars = 0.32

    def sprite(self):
        raise NotImplementedError

    def hazirla(self):
        im = self.sprite()
        self.w, self.h = im.size
        self.surf = pil2surf(im)
        self.x, self.y = float(self.s["x"]), float(self.s["y"])
        self.aci = math.radians(float(self.s.get("aci", 0)))
        self.tasi = self.s.get("tasi")

    def durum(self, t):
        x, y, sc = self.x, self.y, 1.0
        if self.tasi:
            u = inout(ramp(t, float(self.tasi["t"]), 0.45))
            x = x + (float(self.tasi.get("x", x)) - x) * u
            y = y + (float(self.tasi.get("y", y)) - y) * u
            sc = 1 + (float(self.tasi.get("w", self.w)) / self.w - 1) * u if "w" in self.tasi else 1
        return x, y, sc

    def ciz(self, ctx, t):
        q = self.p(t)
        if q <= 0:
            return
        k = back(q) if q < 1 else 1.0
        x, y, sc = self.durum(t)
        ctx.save(); ctx.translate(x, y); ctx.rotate(self.aci * (0.4 + 0.6 * q)); ctx.scale(k * sc, k * sc)
        ctx.set_source_surface(self.surf, -self.w / 2, -self.h / 2); ctx.paint_with_alpha(min(1, q * 3)); ctx.restore()

    def ses(self, iz):
        iz.tek(self.t0, "pop", 0.55)
        if self.tasi:
            iz.tek(float(self.tasi["t"]), "kay", 0.45)


class Cikartma(Pop):
    def sprite(self):
        if self.s.get("resim"):   # gerçek fotoğraf çıkartması (foto_cikartma.py ile Pixabay'den)
            return foto_sprite(self.s["resim"], int(self.s.get("boyut", 240)))
        return cikartma_sprite(self.s["ad"], int(self.s.get("boyut", 200)))


class Ekran(Pop):
    sure_vars = 0.35

    def sprite(self):
        return resim_sprite(self.s["resim"], int(self.s.get("w", 520)))

    def hazirla(self):
        self.s.setdefault("aci", -2)
        super().hazirla()

    def ses(self, iz):
        iz.tek(self.t0, "kay", 0.6)
        if self.tasi:
            iz.tek(float(self.tasi["t"]), "kay", 0.4)


class Ikon(Oge):
    sure_vars = 0.45

    def hazirla(self):
        im = cikartma_sprite(self.s["ad"], int(self.s.get("boyut", 150)), "cizgi", self.rgb)
        self.w, self.h = im.size
        self.surf = pil2surf(im)
        self.x, self.y = float(self.s["x"]) - self.w / 2, float(self.s["y"]) - self.h / 2

    def ciz(self, ctx, t):
        q = self.p(t)
        if q <= 0:
            return
        ctx.save(); ctx.rectangle(self.x, self.y + self.h * (1 - out3(q)) * 0 - 2, self.w * out3(q) + 2, self.h + 4); ctx.clip()
        ctx.set_source_surface(self.surf, self.x, self.y); ctx.paint(); ctx.restore()

    def ses(self, iz):
        iz.yaz(self.t0, self.sure, 0.6, "cizik")


class Grafik(Pop):
    """siyah grafik kartı (referanstaki aracı kurum ekranı gibi) — veri gerçek olmalı (BorsaMCP / TradingView)."""
    sure_vars = 0.3

    def sprite(self):
        s = self.s
        w, h = int(s.get("w", 460)), int(s.get("h", 300))
        im = Image.new("RGBA", (w, h), (17, 18, 20, 255))
        d = ImageDraw.Draw(im)
        d.text((22, 16), str(s.get("baslik", "")), font=font("sans", max(20, h // 12)), fill=(235, 235, 235))
        if s.get("deger"):
            d.text((22, 16 + h // 9), str(s["deger"]), font=font("sans", max(28, h // 7)), fill=(255, 255, 255))
        if s.get("alt"):
            d.text((22, 16 + h // 9 + h // 6), str(s["alt"]), font=font("sans", max(16, h // 16)), fill=self.cizgi_rgb())
        tmp = Path("/tmp") / f"_grafik_{id(self)}.png"
        im.save(tmp)
        out = resim_sprite(tmp, w, kenar=8)
        self.pad = (out.width - w) // 2
        return out

    def cizgi_rgb(self):
        v = self.veri()
        return (80, 205, 120) if v[-1] >= v[0] else (235, 85, 85)

    def veri(self):
        if not hasattr(self, "_v"):
            if self.s.get("veri_dosya"):
                p = Path(self.s["veri_dosya"])
                self._v = json.loads(p.read_text()) if p.suffix == ".json" else [float(x.split(",")[-1]) for x in p.read_text().split()[1:]]
            else:
                self._v = [float(x) for x in self.s["veri"]]
        return self._v

    def hazirla(self):
        self.s.setdefault("aci", -2)
        super().hazirla()
        s = self.s
        w, h = int(s.get("w", 460)), int(s.get("h", 300))
        v = np.array(self.veri(), np.float32)
        lo, hi = v.min(), v.max()
        top = h * 0.42
        xs = np.linspace(22, w - 22, len(v)); ys = h - 22 - (v - lo) / max(hi - lo, 1e-6) * (h - 22 - top)
        self.lp = np.stack([xs, ys], 1) - np.array([w / 2, h / 2])
        self.cizim_sure = float(s.get("sure_cizgi", 1.0))
        self.isaret = s.get("isaret")
        self.cw, self.ch = w, h

    def ciz(self, ctx, t):
        super().ciz(ctx, t)
        q = ramp(t, self.t0 + 0.25, self.cizim_sure)
        if q <= 0:
            return
        x, y, sc = self.durum(t)
        ctx.save(); ctx.translate(x, y); ctx.rotate(self.aci); ctx.scale(sc, sc)
        ctx.set_source_rgba(*c4(self.cizgi_rgb())); ctx.set_line_width(3)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        kismi_yol(ctx, self.lp, q); ctx.stroke()
        if self.isaret is not None and q >= 1:
            u = inout(ramp(t, self.t0 + 0.25 + self.cizim_sure + 0.1, 0.4))
            if u > 0:
                px, py = self.lp[int(self.isaret)]
                ctx.set_source_rgba(*c4(KALEM["kirmizi"])); ctx.set_line_width(5)
                kismi_yol(ctx, elips(px, py, 30, 24), u); ctx.stroke()
        ctx.restore()

    def ses(self, iz):
        iz.tek(self.t0, "kay", 0.6)
        if self.isaret is not None:
            iz.tek(self.t0 + 0.35 + self.cizim_sure, "daire", 0.8, maxd=0.45)


class Cubuk(Oge):
    renk_vars = "murekkep"

    def hazirla(self):
        s = self.s
        self.r = tuple(float(s[k]) for k in ("x", "y", "w", "h"))
        x, y, w, h = self.r
        self.kal = float(s.get("kalinlik", 5))
        self.pts = titrek(np.array([[x, y], [x + w, y + 1], [x + w, y + h], [x, y + h - 1], [x, y]], np.float32), 1.2, self.i)
        self.parca = s.get("parcalar", [])
        self.sure = 0.45

    def ciz(self, ctx, t):
        q = self.p(t)
        if q <= 0:
            return
        x, y, w, h = self.r
        acc = 0.0
        for pc in self.parca:
            oran = float(pc["oran"]); u = out3(ramp(t, float(pc.get("t", self.t0 + 0.5)), 0.4))
            if u > 0:
                px = x + w * acc; pw = w * oran * u
                rgb = renk(pc.get("renk"), "yesil")
                if pc.get("tarali"):
                    ctx.save(); ctx.rectangle(px, y, pw, h); ctx.clip()
                    ctx.set_source_rgba(*c4(rgb)); ctx.set_line_width(5)
                    for k in range(-int(h), int(w * oran) + int(h), 18):
                        ctx.move_to(px + k, y + h); ctx.line_to(px + k + h, y)
                    ctx.stroke(); ctx.restore()
                else:
                    ctx.set_source_rgba(*c4(rgb, 0.95)); ctx.rectangle(px, y + 3, pw, h - 6); ctx.fill()
                if acc > 0:
                    ctx.set_source_rgba(*c4(self.rgb)); ctx.set_line_width(4); ctx.move_to(px, y); ctx.line_to(px, y + h); ctx.stroke()
            acc += oran
        self.kalem(ctx); kismi_yol(ctx, self.pts, q); ctx.stroke()

    def ses(self, iz):
        iz.cizgi(self.t0, 0.25, 0.7); iz.cizgi(self.t0 + 0.22, 0.22, 0.6)
        for pc in self.parca:
            iz.yaz(float(pc.get("t", self.t0 + 0.5)), 0.35, 0.5, "cizik")


class Pasta(Oge):
    sure_vars, renk_vars = 0.6, "turuncu"

    def hazirla(self):
        s = self.s
        self.cx, self.cy, self.rr = float(s["x"]), float(s["y"]), float(s.get("r", 70))
        self.oran = float(s.get("oran", 0.33))
        self.halka = titrek(elips(self.cx, self.cy, self.rr, self.rr, 1.02, -math.pi / 2), 1.0, self.i)

    def ciz(self, ctx, t):
        q = self.p(t, d=0.35)
        if q <= 0:
            return
        u = out3(ramp(t, self.t0 + 0.35, self.sure))
        if u > 0:
            a0 = -math.pi / 2
            ctx.move_to(self.cx, self.cy); ctx.arc(self.cx, self.cy, self.rr - 2, a0, a0 + 2 * math.pi * self.oran * u); ctx.close_path()
            ctx.set_source_rgba(*c4(self.rgb)); ctx.fill_preserve()
            ctx.set_source_rgba(*c4(KALEM["murekkep"])); ctx.set_line_width(4); ctx.stroke()
        ctx.set_source_rgba(*c4(KALEM["murekkep"])); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        kismi_yol(ctx, self.halka, q); ctx.stroke()

    def ses(self, iz):
        iz.tek(self.t0, "daire", 0.8, maxd=0.4); iz.yaz(self.t0 + 0.35, self.sure * 0.8, 0.45, "cizik")



class Kart(Oge):
    """yuvarlak köşeli bilgi kartı (19.12.2026, Semih'in referans görselleri): kara tahtada renkli başlık bantlı kart,
    video modunda buzlu cam kart (arkası bulanıklaşır). x, y, w, h · renk yesil|mavi|altin|kirmizi|gri · baslik, alt, alt_t ·
    baslik_boy(50) alt_boy(38) · baslik_h · cam (video modunda varsayılan açık) · hiza(m|l)"""
    sure_vars = 0.35
    RENK = {"yesil": (122, 204, 142), "mavi": (126, 172, 214), "altin": (228, 192, 96), "kirmizi": (236, 104, 88), "gri": (205, 210, 210)}

    def hazirla(self):
        s = self.s
        self.x, self.y, self.w, self.h = (float(s[k]) for k in ("x", "y", "w", "h"))
        self.tint = self.RENK.get(s.get("renk", "gri"), self.RENK["gri"])
        self.gri = s.get("renk", "gri") == "gri"
        self.cam = bool(s.get("cam", False))
        self.alt_t = float(s.get("alt_t", self.t0))
        self.ts = self.as_ = None
        bb, ab = int(s.get("baslik_boy", 50)), int(s.get("alt_boy", 38))
        if s.get("baslik"):
            im = yazi_sprite(str(s["baslik"]), "kart", bb, (242, 242, 238), None, "m"); self.ts = (pil2surf(im), im.size)
        if s.get("alt"):
            im = yazi_sprite(str(s["alt"]), "kart_alt", ab, tuple(int(c * 0.55 + 230 * 0.45) for c in self.tint), None, "m"); self.as_ = (pil2surf(im), im.size)
        self.hb = float(s.get("baslik_h", (bb * 1.25 + (ab * 1.2 if self.as_ else 0) + 26) if self.ts else 0))
        self.mask = None

    def yol(self, ctx, x, y, w, h, r=22):
        ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()

    def ciz(self, ctx, t):
        q = out3(self.p(t))
        if q <= 0:
            return
        a, k = min(1.0, q * 1.4), 0.95 + 0.05 * q
        x, y, w, h = self.x, self.y, self.w, self.h
        ctx.save(); ctx.translate(x + w / 2, y + h / 2); ctx.scale(k, k); ctx.translate(-(x + w / 2), -(y + h / 2))
        self.yol(ctx, x + 3, y + 6, w, h); ctx.set_source_rgba(0, 0, 0, 0.28 * a); ctx.fill()          # gölge
        self.yol(ctx, x, y, w, h)
        if self.cam:
            ctx.set_source_rgba(16 / 255, 24 / 255, 27 / 255, 0.55 * a); ctx.fill_preserve()
        else:
            ctx.set_source_rgba(1, 1, 1, 0.035 * a); ctx.fill_preserve()
        ctx.set_source_rgba(*c4(self.tint, (0.05 if self.gri else 0.09) * a)); ctx.fill()
        if self.hb > 0:
            ctx.save(); self.yol(ctx, x, y, w, h); ctx.clip()
            ctx.rectangle(x, y, w, self.hb); ctx.set_source_rgba(*c4(self.tint, (0.10 if self.gri else 0.26) * a)); ctx.fill()
            if self.hb < h - 4:
                ctx.move_to(x, y + self.hb); ctx.line_to(x + w, y + self.hb); ctx.set_line_width(2)
                ctx.set_source_rgba(*c4(self.tint, (0.35 if self.gri else 0.8) * a)); ctx.stroke()
            ctx.restore()
        self.yol(ctx, x, y, w, h); ctx.set_line_width(2.5)
        ctx.set_source_rgba(*c4(self.tint, (0.38 if self.gri else 0.9) * a)); ctx.stroke()
        if self.cam:
            ctx.move_to(x + 24, y + 1.5); ctx.line_to(x + w - 24, y + 1.5); ctx.set_line_width(1.5)
            ctx.set_source_rgba(1, 1, 1, 0.22 * a); ctx.stroke()
        if self.ts:
            sf, (tw, th) = self.ts
            cy = y + (self.hb * (0.36 if self.as_ else 0.5) if self.hb > 0 else h / 2)
            ctx.set_source_surface(sf, x + w / 2 - tw / 2, cy - th / 2); ctx.paint_with_alpha(a)
        if self.as_ and t >= self.alt_t:
            sf, (tw, th) = self.as_
            b = min(1.0, (t - self.alt_t) / 0.25) * a
            ctx.set_source_surface(sf, x + w / 2 - tw / 2, y + self.hb * 0.74 - th / 2); ctx.paint_with_alpha(b)
        ctx.restore()

    def buzla(self, can, t, a=1.0):
        """video modunda kartın arkasını bulanıklaştır (buzlu cam)"""
        q = out3(self.p(t)) * a
        if not self.cam or q <= 0:
            return can
        x0, y0 = max(0, int(self.x)), max(0, int(self.y)); x1, y1 = min(W, int(self.x + self.w)), min(H, int(self.y + self.h))
        if x1 <= x0 or y1 <= y0:
            return can
        if self.mask is None:
            m = np.zeros((y1 - y0, x1 - x0), np.uint8); r = 22
            cv2.rectangle(m, (r, 0), (m.shape[1] - r, m.shape[0]), 255, -1); cv2.rectangle(m, (0, r), (m.shape[1], m.shape[0] - r), 255, -1)
            for cx, cy in ((r, r), (m.shape[1] - r, r), (r, m.shape[0] - r), (m.shape[1] - r, m.shape[0] - r)):
                cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
            self.mask = cv2.GaussianBlur(m, (0, 0), 1.2).astype(np.float32) / 255
        reg = can[y0:y1, x0:x1]
        sm = cv2.resize(reg, ((x1 - x0) // 4, (y1 - y0) // 4), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), 5)
        bl = cv2.resize(sm, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
        m = (self.mask * q)[..., None]
        can = can.copy()
        can[y0:y1, x0:x1] = (reg.astype(np.float32) * (1 - m) + bl.astype(np.float32) * m).astype(np.uint8)
        return can

    def ses(self, iz):
        iz.tek(self.t0, "kay", 0.45)


class Seviye(Oge):
    """destek/direnç anlatımı (25.12.2026): fiyat çizgisi aşama aşama çizilir, seviye çizgisi + yığılan stop etiketleri, sonra patlama.
    x, y, w, h · fiyat [[0-1 konum, fiyat]..] · asama [{t, son(index), sure, renk}..] (her aşama çizgiyi o noktaya uzatır)
    seviye {fiyat, t, metin} · stoplar {fiyatlar[..], t, ara(0.18) | zamanlar[..], metinler[..], patla_t} · alt/ust (fiyat aralığı) · ornek (varsayılan true: "örnek" yazar)"""

    def hazirla(self):
        s = self.s
        self.x, self.y, self.w, self.h = (float(s[k]) for k in ("x", "y", "w", "h"))
        f = np.array(s["fiyat"], np.float32)
        sv, st = s.get("seviye") or {}, s.get("stoplar") or {}
        hepsi = list(f[:, 1]) + ([sv["fiyat"]] if sv else []) + list(st.get("fiyatlar", []))
        self.lo, self.hi = float(s.get("alt", min(hepsi))), float(s.get("ust", max(hepsi)))
        self.pts = np.stack([self.x + f[:, 0] * self.w, [self.fy(v) for v in f[:, 1]]], 1).astype(np.float32)
        self.asama = [{"t": float(a["t"]), "son": int(a["son"]), "sure": float(a.get("sure", 0.8)), "renk": renk(a.get("renk"), "lacivert")} for a in s["asama"]]
        self.t0 = min([self.t0] + [a["t"] for a in self.asama]) if "t" in s else min(a["t"] for a in self.asama)
        self.sev, self.stp = sv, st
        boy = int(s.get("boy", 42))
        self.sev_s = pil2surf_wh(yazi_sprite(sv.get("metin", f"destek {sv['fiyat']}"), "el", boy, renk("yesil"))) if sv else None
        self.etk = []
        for k, v in enumerate(st.get("fiyatlar", [])):
            m = st["metinler"][k] if st.get("metinler") else "stop"
            tk = float(st["zamanlar"][k]) if st.get("zamanlar") else float(st["t"]) + k * float(st.get("ara", 0.18))
            self.etk.append((tk, self.fy(v),
                             pil2surf_wh(yazi_sprite(m, "el", int(boy * 0.8), renk("sari"))),
                             pil2surf_wh(yazi_sprite("satış", "el", int(boy * 0.8), renk("kirmizi")))))
        self.orn = pil2surf_wh(yazi_sprite("örnek", "el", 32, renk("murekkep"))) if s.get("ornek", True) else None

    def fy(self, v):
        return self.y + self.h * (1 - (float(v) - self.lo) / max(self.hi - self.lo, 1e-6))

    def kutusu(self):
        return self.x, self.y, self.w, self.h

    def olaylar(self):
        r = [a["t"] for a in self.asama] + [e[0] for e in self.etk]
        r += [float(self.sev["t"])] if self.sev else []
        return r + ([float(self.stp["patla_t"])] if self.stp.get("patla_t") is not None else [])

    def ciz(self, ctx, t):
        if self.orn and t >= self.t0:
            sf, (tw, th) = self.orn
            ctx.set_source_surface(sf, self.x + self.w - tw, self.y - th); ctx.paint_with_alpha(ramp(t, self.t0, 0.3))
        if self.sev and t >= float(self.sev["t"]):
            q = out3(ramp(t, float(self.sev["t"]), 0.45)); yy = self.fy(self.sev["fiyat"])
            ctx.save(); ctx.set_source_rgba(*c4(renk("yesil"))); ctx.set_line_width(5); ctx.set_dash([18, 12])
            ctx.move_to(self.x, yy); ctx.line_to(self.x + self.w * q, yy); ctx.stroke(); ctx.restore()
            sf, (tw, th) = self.sev_s
            ctx.set_source_surface(sf, self.x, yy + 10);   # çizginin altı: fiyat çizgisi yazıyı kesmesin
            ctx.paint_with_alpha(ramp(t, float(self.sev["t"]) + 0.2, 0.25))
        pt = self.stp.get("patla_t")
        n = max(1, len(self.etk))
        for k, (ts, yy, dur_s, sat_s) in enumerate(self.etk):
            if t < ts:
                continue
            patla = pt is not None and t >= float(pt) + k * 0.07
            sf, (tw, th) = sat_s if patla else dur_s
            u = back(ramp(t, float(pt) + k * 0.07, 0.25)) if patla else back(ramp(t, ts, 0.28))
            cx = self.x + self.w * (0.21 + 0.44 * (k + 0.5) / n)   # yığın çizgi boyunca yana dizilir, üst üste binmez
            rr = renk("kirmizi") if patla else renk("sari")
            ctx.save(); ctx.translate(cx, yy); ctx.scale(max(u, 0.01), max(u, 0.01))
            ctx.rectangle(-tw / 2 - 8, -th / 2 - 4, tw + 16, th + 8); ctx.set_source_rgba(*c4(rr, 0.20 if patla else 0.12)); ctx.fill_preserve()
            ctx.set_source_rgba(*c4(rr)); ctx.set_line_width(3); ctx.stroke()
            ctx.set_source_surface(sf, -tw / 2, -th / 2); ctx.paint(); ctx.restore()
        bas = 0
        for a in self.asama:
            q = inout(ramp(t, a["t"], a["sure"]))
            if q > 0:
                ctx.set_source_rgba(*c4(a["renk"])); ctx.set_line_width(8)
                ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
                r = kismi_yol(ctx, self.pts[bas:a["son"] + 1], q); ctx.stroke()
                if q < 1 and r is not None:   # çizginin ucunda canlı nokta
                    seg = self.pts[bas:a["son"] + 1]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(seg, axis=0).T))]
                    px, py = np.interp(q * d[-1], d, seg[:, 0]), np.interp(q * d[-1], d, seg[:, 1])
                    ctx.arc(px, py, 11, 0, 2 * math.pi); ctx.fill()
            bas = a["son"]

    def ses(self, iz):
        for a in self.asama:
            iz.cizgi(a["t"], a["sure"], 0.85)
        if self.sev:
            iz.cizgi(float(self.sev["t"]), 0.4, 0.7)
        for e in self.etk:
            iz.tek(e[0], "pop", 0.35)


class Sayac(Oge):
    """dönen rakam (25.12.2026): deger → yeni (yeni_t anında). Artı yeşil, eksi kırmızı; renk işaretle birlikte değişir.
    x, y, boy(110) · deger, yeni, yeni_t · sure(0.7) · bas(0) · birim(" TL") · isaret(true: + / − yazar)"""
    sure_vars = 0.7

    def hazirla(self):
        s = self.s
        self.x, self.y, self.boy = float(s["x"]), float(s["y"]), int(s.get("boy", 110))
        self.v0, self.v1 = float(s.get("bas", 0)), float(s["deger"])
        self.v2 = float(s["yeni"]) if s.get("yeni") is not None else None
        self.t2 = float(s["yeni_t"]) if self.v2 is not None else None
        self.onb = {}
        en = max((self.sp(v)[1][0] for v in (self.v1, self.v2 if self.v2 is not None else self.v1)))
        self.w, self.h = en, self.sp(self.v1)[1][1]

    def yazi(self, v):
        n = int(round(v)); g = f"{abs(n):,}".replace(",", ".")
        i = ("+" if n > 0 else "−" if n < 0 else "") if self.s.get("isaret", True) else ("−" if n < 0 else "")
        return f"{i}{g}{self.s.get('birim', ' TL')}"

    def sp(self, v):
        m = self.yazi(v)
        if m not in self.onb:
            rgb = renk("kirmizi") if round(v) < 0 else renk("yesil") if self.s.get("isaret", True) and round(v) > 0 else self.rgb
            self.onb[m] = pil2surf_wh(yazi_sprite(m, "kalem", self.boy, rgb, self.s.get("kontur")))
        return self.onb[m]

    def kutusu(self):
        return self.x - self.w / 2, self.y - self.h / 2, self.w, self.h

    def olaylar(self):
        return [self.t0] + ([self.t2] if self.t2 is not None else [])

    def ciz(self, ctx, t):
        if t < self.t0:
            return
        u = out3(ramp(t, self.t0, self.sure)); v = self.v0 + (self.v1 - self.v0) * u; k = 1.0
        if self.t2 is not None and t >= self.t2:
            q = ramp(t, self.t2, self.sure); v = self.v1 + (self.v2 - self.v1) * inout(q)
            k = 1 + 0.10 * math.sin(math.pi * clamp(q))
        yuvar = 10 ** max(0, len(str(int(max(abs(self.v1), abs(self.v2 or 0), 1)))) - 3)
        bitti = (t >= self.t0 + self.sure) if self.t2 is None or t < self.t2 else (t >= self.t2 + self.sure)
        sf, (tw, th) = self.sp(v if bitti else round(v / yuvar) * yuvar)
        ctx.save(); ctx.translate(self.x, self.y); ctx.scale(k, k)
        ctx.set_source_surface(sf, -tw / 2, -th / 2); ctx.paint_with_alpha(ramp(t, self.t0, 0.12)); ctx.restore()

    def ses(self, iz):
        for a in self.olaylar():
            iz.tik(a, 4, 0.5); iz.tek(a + self.sure * 0.9, "pop", 0.35)


def pil2surf_wh(im):
    return pil2surf(im), im.size


TIPLER = {"yazi": Yazi, "not": Not, "ok": Ok, "cizgi": Cizgi, "kutu": Kutu, "daire": Daire, "kume": Kume,
          "cikartma": Cikartma, "ikon": Ikon, "ekran": Ekran, "grafik": Grafik, "cubuk": Cubuk, "pasta": Pasta, "kart": Kart, "seviye": Seviye, "sayac": Sayac}


# ───────────────────────────── tahta ─────────────────────────────
class Tahta:
    def __init__(self, spec, dur, kok: Path):
        self.spec, self.dur = spec, dur
        self.mod = spec.get("mod", "tahta")
        self.temizle = sorted(float(o["t"]) for o in spec.get("ogeler", []) if o.get("tip") == "temizle")
        self.ogeler = []
        for i, o in enumerate(spec.get("ogeler", [])):
            if o.get("tip") == "temizle":
                continue
            for k in ("resim", "veri_dosya"):
                if o.get(k) and not Path(o[k]).is_absolute():
                    o[k] = str(kok / o[k])
            if o["tip"] not in TIPLER:
                raise SystemExit(f"bilinmeyen öğe tipi: {o['tip']} (var olanlar: {', '.join(TIPLER)})")
            self.ogeler.append(TIPLER[o["tip"]](o, i))
        self.giris = spec.get("giris", "kucul") if self.mod == "tahta" else "kesme"
        self.cikis = spec.get("cikis", "buyu") if self.mod == "tahta" else "kesme"
        self.GD, self.CD = 0.45, 0.4

    def bitis(self, o):
        if o.s.get("bit") is not None:   # 25.12.2026: tek öğe erken kalkar (konuşmayla değişen başlık satırı)
            return min([float(o.s["bit"])] + [c for c in self.temizle if c > o.t0])
        for c in self.temizle:
            if c > o.t0:
                return c
        return None

    def katman(self, t):
        """öğelerin t anındaki çizimi → premultiplied BGRA numpy (H, W, 4)"""
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        ctx = cairo.Context(surf)
        cik = 1.0
        if self.cikis == "buyu":
            cik = 1 - ramp(t, self.dur - self.CD - 0.05, 0.2)
        for o in self.ogeler:
            if t < min([o.t0] + [getattr(o, "fos_t", o.t0)]) - 1e-3:
                continue
            c = self.bitis(o)
            a = cik
            if c is not None:
                if t >= c + 0.28:
                    continue
                if t >= c:
                    a *= 1 - (t - c) / 0.28
            if a <= 0.001:
                continue
            if a < 0.999:
                ctx.push_group(); o.ciz(ctx, t); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
            else:
                o.ciz(ctx, t)
        surf.flush()
        return np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()

    def ses_izi(self, path):
        iz = SesIzi(self.dur)
        if self.giris == "kucul":
            iz.tek(0.0, "kay", 0.7)
        for o in self.ogeler:
            if o.t0 < self.dur:
                o.ses(iz)
        for c in self.temizle:
            iz.tek(c, "cevir", 0.9)
        iz.x = iz.x[: int(self.dur * 48000)]
        iz.yazdir(path)


def bindir(dst_u8, lay):
    """premultiplied BGRA katman → RGB uint8 tuval üstüne"""
    a = lay[..., 3:4].astype(np.uint16)
    rgb = lay[..., [2, 1, 0]].astype(np.uint16)
    return (rgb + dst_u8.astype(np.uint16) * (255 - a) // 255).astype(np.uint8)


# ───────────────────────────── konuşan yerleşimi ─────────────────────────────
def yuz_olc(seg, dur):
    try:
        import teeth
        det = teeth.make_detector()
    except Exception as e:
        print("yüz ölçülemedi (teeth/mediapipe yok):", e); return None
    cap = cv2.VideoCapture(str(seg)); ch, cx, ft = [], [], []
    for u in (0.15, 0.4, 0.65, 0.9):
        cap.set(cv2.CAP_PROP_POS_MSEC, dur * u * 1000); ok, fr = cap.read()
        if not ok:
            continue
        fr = cv2.resize(fr, (W, H))
        lm = teeth.landmarks(det, fr)
        if lm is not None:
            ch.append(lm[152][1]); cx.append(lm[1][0]); ft.append(lm[10][1])
    try:
        det.close()
    except Exception:
        pass
    if not ch:
        return None
    return float(np.median(ch)), float(np.median(cx)), float(np.median(ft))


class Kisi:
    def __init__(self, cfg, olcum):
        self.cfg = cfg
        self.kenar = int(cfg.get("kenar", 16)); self.kont = int(cfg.get("kontur_kalinlik", 4))
        self.kont_rgb = renk(cfg.get("kontur", "murekkep"))
        cene_y = float(cfg.get("cene_y", 1350))
        if "olcek" in cfg:
            s = float(cfg["olcek"])
        elif olcum:
            s = clamp((H - cene_y) / max(H - olcum[0], 1), 0.48, 0.72)
        else:
            s = 0.6
        self.s = s
        self.ox = W - W * s if cfg.get("sag", True) else 0
        self.oy = H - H * s
        if "x" in cfg:
            self.ox = float(cfg["x"])
        if "y" in cfg:
            self.oy = float(cfg["y"])
        self.olcum = olcum
        if olcum:
            alin = self.oy + olcum[2] * s
            print(f"konuşan: ölçek {s:.2f}, çene → y {self.oy + olcum[0] * s:.0f}, alın → y {alin:.0f} · "
                  f"TAHTA ALANI y 220–{alin - 130:.0f} (saç payı dahil; sağ alt köşe x>{self.ox:.0f} konuşanın)")
        k = 2 * self.kenar + 1
        self.k1 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        k2 = 2 * (self.kenar + self.kont) + 1
        self.k2 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k2, k2))

    def yerlestir(self, can, fr, al, s, ox, oy, kenar_a=1.0):
        """can: RGB uint8 tuval, fr: RGB uint8 (H,W), al: float32 0-1 (H,W). s/ox/oy: anlık yerleşim."""
        w, h = max(2, int(round(W * s))), max(2, int(round(H * s)))
        f2 = cv2.resize(fr, (w, h), interpolation=cv2.INTER_AREA)
        a2 = cv2.resize(al, (w, h), interpolation=cv2.INTER_AREA)
        P = self.kenar + self.kont + 4
        ab = (a2 > 0.5).astype(np.uint8) * 255
        ab = cv2.copyMakeBorder(ab, P, P, P, P, cv2.BORDER_REPLICATE)   # kadraj kenarında kontur çizilmesin
        e1 = cv2.GaussianBlur(cv2.dilate(ab, self.k1), (0, 0), 1.1)[P:-P, P:-P].astype(np.float32) / 255
        e2 = cv2.GaussianBlur(cv2.dilate(ab, self.k2), (0, 0), 1.1)[P:-P, P:-P].astype(np.float32) / 255
        # sol kadraj kenarında kesik varsa yumuşak sön
        ramp_x = np.clip(np.arange(w, dtype=np.float32) / 40.0, 0, 1)[None, :]
        ramp_y = np.clip(np.arange(h, dtype=np.float32) / 30.0, 0, 1)[:, None]
        rr = ramp_x * ramp_y
        a2, e1, e2 = a2 * rr, e1 * rr * kenar_a, e2 * rr * kenar_a
        x0, y0 = int(round(ox)), int(round(oy))
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
        if X1 <= X0 or Y1 <= Y0:
            return can
        sx, sy = X0 - x0, Y0 - y0
        reg = can[Y0:Y1, X0:X1].astype(np.float32)
        sl = (slice(sy, sy + Y1 - Y0), slice(sx, sx + X1 - X0))
        ink = np.array(self.kont_rgb, np.float32)
        reg = reg * (1 - e2[sl][..., None]) + ink * e2[sl][..., None]
        reg = reg * (1 - e1[sl][..., None]) + 255 * e1[sl][..., None]
        reg = reg * (1 - a2[sl][..., None]) + f2[sl].astype(np.float32) * a2[sl][..., None]
        can[Y0:Y1, X0:X1] = np.clip(reg, 0, 255).astype(np.uint8)
        return can


# ───────────────────────────── render ─────────────────────────────
def okuyucu(path, gray=False, fps=FPS):
    pix, ch = ("gray", 1) if gray else ("rgb24", 3)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps={fps},scale={W}:{H}:flags=bilinear",
                          "-pix_fmt", pix, "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    sz = W * H * ch
    while True:
        b = p.stdout.read(sz)
        if len(b) < sz:
            break
        a = np.frombuffer(b, np.uint8)
        yield a.reshape(H, W) if gray else a.reshape(H, W, 3)
    p.kill(); p.wait()


def kare_uret(tahta, kisi, fr, al, t):
    pap = kagit()
    if tahta.mod == "video":
        can = fr.copy()
        for o in tahta.ogeler:
            if isinstance(o, Kart) and o.cam and t >= o.t0:
                c = tahta.bitis(o); a = 1.0
                if c is not None and t >= c:
                    a = max(0.0, 1 - (t - c) / 0.28)
                if a > 0:
                    can = o.buzla(can, t, a)
        return bindir(can, tahta.katman(t))
    s, ox, oy, pa, ka = kisi.s, kisi.ox, kisi.oy, 1.0, 1.0
    if tahta.giris == "kucul" and t < tahta.GD:
        u = inout(t / tahta.GD)
        s, ox, oy = 1 + (kisi.s - 1) * u, kisi.ox * u, kisi.oy * u
        pa, ka = out3(clamp(t / 0.16)), u
    if tahta.cikis == "buyu" and t > tahta.dur - tahta.CD:
        u = inout(clamp((tahta.dur - t) / tahta.CD))
        s, ox, oy = 1 + (kisi.s - 1) * u, kisi.ox * u, kisi.oy * u
        pa, ka = out3(clamp((tahta.dur - t) / 0.16)), u
    can = pap.copy() if pa >= 0.999 else (fr.astype(np.float32) * (1 - pa) + pap.astype(np.float32) * pa).astype(np.uint8)
    can = bindir(can, tahta.katman(t))
    af = al.astype(np.float32) / 255
    if kisi.cfg.get("koltuk_sil"):   # 25.12.2026: alt köşelerde maskeye takılan açık renk koltuk parçası (koyu kıyafette)
        y0, xl, xr = int(H * 0.78), int(W * 0.32), int(W * 0.80)
        for sl in ((slice(y0, H), slice(0, xl)), (slice(y0, H), slice(xr, W))):
            lum = cv2.GaussianBlur(cv2.cvtColor(fr[sl], cv2.COLOR_RGB2GRAY), (0, 0), 4)
            ac = cv2.dilate((lum > 78).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
            af[sl] *= 1 - cv2.GaussianBlur(ac, (0, 0), 3)
    return kisi.yerlestir(can, fr, af, s, ox, oy, ka)


def segment_al(base, at, dur, out):
    seg = out.with_suffix(".src.mp4")
    key = f"{Path(base).resolve()}|{Path(base).stat().st_mtime:.0f}|{at:.3f}|{dur:.3f}"
    kf = seg.with_suffix(".key")
    if seg.exists() and kf.exists() and kf.read_text() == key:
        return seg
    for old in seg.parent.glob(seg.stem + ".alfa*"):
        old.unlink()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{at + 0.017:.3f}", "-t", f"{dur:.3f}", "-i", str(base), "-vf", f"fps={FPS}",
                    "-c:v", "libx264", "-crf", "12", "-c:a", "aac", "-b:a", "256k", str(seg)], check=True)
    kf.write_text(key)
    return seg


def sure_of(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return float(r.stdout.strip())


def calistir(spec, seg, out, at=None, stills=None, kok=Path(".")):
    dur = sure_of(seg)
    tahta = Tahta(spec, dur, kok)
    kisi, alfa = None, None
    if tahta.mod == "tahta":
        import kesit
        alfa = kesit.alfa_uret(seg)
        kisi = Kisi(spec.get("kisi", {}), yuz_olc(seg, dur))
    out.parent.mkdir(parents=True, exist_ok=True)
    if stills:
        cap = cv2.VideoCapture(str(seg)); capa = cv2.VideoCapture(str(alfa)) if alfa else None
        ims = []
        for t in stills:
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = cap.read()
            fr = cv2.cvtColor(cv2.resize(fr, (W, H)), cv2.COLOR_BGR2RGB)
            al = None
            if capa is not None:
                capa.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok2, a = capa.read()
                al = cv2.resize(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), (W, H))
            im = Image.fromarray(kare_uret(tahta, kisi, fr, al, t))
            ImageDraw.Draw(im).text((30, 30), f"{t:.1f} sn" + (f"  (çıktı {at + t:.1f})" if at is not None else ""), font=font("sans", 40), fill=(220, 40, 40))
            ims.append(im.resize((W // 2, H // 2)))
        sheet = Image.new("RGB", (len(ims) * (W // 2 + 10), H // 2), "white")
        for i, im in enumerate(ims):
            sheet.paste(im, (i * (W // 2 + 10), 0))
        sheet.save(out, quality=88); print(out); return
    sesw = out.with_suffix(".sfx.wav")
    tahta.ses_izi(sesw)
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", str(seg), "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest", str(out)], stdin=subprocess.PIPE)
    fa = okuyucu(alfa, gray=True) if alfa else None
    n = 0
    for fr in okuyucu(seg):
        t = n / FPS
        al = next(fa) if fa is not None else None
        wr.stdin.write(kare_uret(tahta, kisi, fr, al, t).tobytes()); n += 1
    wr.stdin.close(); wr.wait()
    if at is not None:
        out.with_suffix(".sfx.json").write_text(json.dumps([{"t": round(at, 3), "file": str(sesw.resolve()), "goreli_db": -18}], indent=1))
    print(f"{out} | {n} kare, {len(tahta.ogeler)} öğe, ses izi {sesw.name}")


def denetle(spec, dur, kok, alt=None):
    """render'dan önce yerleşim + tempo denetimi (25.12.2026). HATA varsa çıkış 1."""
    T = Tahta(spec, dur, kok); hata, uyari = [], []
    def ad(o):
        return f"{o.s['tip']} '{str(o.s.get('metin', o.s.get('baslik', o.s.get('deger', o.s.get('ad', '')))))[:26]}' (t {o.t0:.1f})"
    def yazi_kutu(o):
        if isinstance(o, Yazi):
            return o.x + 6, o.y + 6, o.w - 12, o.h - 12
        return o.kutusu() if isinstance(o, (Seviye, Sayac)) else None
    kutular, olay = [], []
    for o in T.ogeler:
        c = T.bitis(o); son = min(c if c is not None else dur, dur)
        olay += o.olaylar() if hasattr(o, "olaylar") else [o.t0]
        olay += [e.t0 for e in getattr(o, "ek", [])] + ([o.alt_t] if isinstance(o, Kart) else [])
        if o.t0 >= dur:
            hata.append(f"{ad(o)}: segment {dur:.1f} sn'de bitiyor, hiç görünmez"); continue
        b = yazi_kutu(o)
        if b and son - o.t0 < 1.0:
            uyari.append(f"{ad(o)}: ekranda sadece {son - o.t0:.1f} sn kalıyor")
        if isinstance(o, Kart):
            for sp in (o.ts, o.as_):
                if sp and sp[1][0] > o.w - 24:
                    hata.append(f"{ad(o)}: kart yazısı {sp[1][0]} px, kart {o.w:.0f} px — taşıyor")
            b2 = (o.x, o.y, o.w, o.h)
        else:
            b2 = b
        if b2:
            x, y, w, h = b2
            if x < 58 or x + w > 1022:
                hata.append(f"{ad(o)}: yatayda taşıyor (x {x:.0f}–{x + w:.0f}, sınır 60–1020)")
            if y < 218:
                hata.append(f"{ad(o)}: Instagram üst arayüzünün altında (y {y:.0f} < 220)")
            if alt and T.mod == "tahta" and y + h > alt:
                hata.append(f"{ad(o)}: altyazı/konuşan bandına iniyor (y {y + h:.0f} > {alt:.0f})")
        if b:
            kutular.append((o, b, o.t0, son))
        for kel in str(o.s.get("metin", "")).split():
            if len(kel) > 5 and kel.isalpha() and kel.isupper():
                uyari.append(f"{ad(o)}: '{kel}' tamamı büyük harf")
    for i, (o, b, s0, e0) in enumerate(kutular):
        for o2, b2, s1, e1 in kutular[i + 1:]:
            if min(e0, e1) - max(s0, s1) <= 0.05 or Seviye in (type(o), type(o2)):
                continue
            ix = min(b[0] + b[2], b2[0] + b2[2]) - max(b[0], b2[0]); iy = min(b[1] + b[3], b2[1] + b2[3]) - max(b[1], b2[1])
            if ix > 4 and iy > 4 and ix * iy > 0.04 * min(b[2] * b[3], b2[2] * b2[3]):
                hata.append(f"{ad(o)} ile {ad(o2)} üst üste biniyor")
    if T.mod == "tahta":
        z = sorted([0.0] + [x for x in olay + T.temizle if x < dur] + [dur])
        for a, b in zip(z, z[1:]):
            if b - a > 4.0:
                uyari.append(f"{a:.1f}–{b:.1f} sn arası {b - a:.1f} sn boyunca tahtada yeni bir şey olmuyor")
    for h in hata:
        print("HATA ", h)
    for u in uyari:
        print("UYARI", u)
    print(f"denetim: {len(T.ogeler)} öğe, {len(hata)} hata, {len(uyari)} uyarı")
    return not hata


def kelimeler(E: Path, at, dur):
    import kcap
    for w in kcap.words_out(E):
        if at - 0.05 <= w["s"] < at + dur:
            print(f"{w['s'] - at:6.2f}  {w['text']}")


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "kelimeler":
        ap = argparse.ArgumentParser(); ap.add_argument("x"); ap.add_argument("edit_dir", type=Path)
        ap.add_argument("--at", type=float, required=True); ap.add_argument("--dur", type=float, default=999)
        a = ap.parse_args(); kelimeler(a.edit_dir, a.at, a.dur); return
    if len(sys.argv) > 1 and sys.argv[1] == "denetle":
        ap = argparse.ArgumentParser(); ap.add_argument("x"); ap.add_argument("spec", type=Path)
        ap.add_argument("--dur", type=float, required=True); ap.add_argument("--alt", type=float, help="öğelerin inebileceği en alt y (altyazı y − 60)")
        a = ap.parse_args(); raise SystemExit(0 if denetle(json.loads(a.spec.read_text()), a.dur, a.spec.parent, a.alt) else 1)
    ap = argparse.ArgumentParser()
    ap.add_argument("spec", type=Path)
    ap.add_argument("--in", dest="inp", type=Path)
    ap.add_argument("--base", type=Path); ap.add_argument("--at", type=float); ap.add_argument("--dur", type=float)
    ap.add_argument("--still", help="virgüllü saniyeler (segment içi): kare sayfası")
    ap.add_argument("-o", "--out", type=Path, required=True)
    a = ap.parse_args()
    spec = json.loads(a.spec.read_text())
    seg = segment_al(a.base, a.at, a.dur, a.out) if a.base else a.inp
    stills = [float(x) for x in a.still.split(",")] if a.still else None
    calistir(spec, seg, a.out, a.at, stills, a.spec.parent)


if __name__ == "__main__":
    main()
