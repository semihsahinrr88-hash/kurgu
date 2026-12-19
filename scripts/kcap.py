"""STANDART ALTYAZI (20.10.2026 Semih onayladı) — kelime kutulu altyazı (karaoke) — referans: oguzhan.guzelkaralar. ORTALI, beyaz kalın, söylenen kelime yarı saydam kutuda.

make_ass.py'nin (sola hizalı, renkli kelime) alternatifi; çıktı bir ALFA KATMANI (.mov, qtrle) — final birleştirmede
ass yerine EN SON overlay edilir. Her kelime-durumu tek PNG, ffmpeg concat ile 30 fps'e dökülür (hızlı).

Kullanım:
  python3 kcap.py <edit_dir> [-o <edit_dir>/kcap.mov] [--skip 51.5-54.9,...] [--words 5] [--y 1290]
Gereken: <edit_dir>/edl.json (+ offs.json varsa gerçek zamanlar onunla), transcripts/<kaynak>.json
split layout'lu range'lerde altyazı panel şeridine (y≈690) koyu mürekkeple taşınır.
"""
from __future__ import annotations
import argparse, json, os, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

_B = Path(__file__).resolve().parent
PKG = _B if (_B / "fonts").exists() else _B.parent
STIL = os.environ.get("KCAP_STIL", "s1")   # s1 = Stüdyo 1 (kelime kutulu) · s2 = Stüdyo 2 tahta (küçük beyaz, kutusuz) — --stil ile
for _i, _a in enumerate(sys.argv):
    if _a == "--stil" and _i + 1 < len(sys.argv):
        STIL = sys.argv[_i + 1]
SIZE = int(os.environ.get("KCAP_SIZE", 56 if STIL == "s1" else 46))  # 20.10: 68 fazla büyük bulundu (Semih) → A altyazısıyla aynı görünür boy
F = ImageFont.truetype(str(PKG / "fonts" / ("Montserrat-ExtraBold.ttf" if STIL == "s1" else "Montserrat-SemiBold.ttf")), SIZE)
W, H = 1080, 1920


def words_out(E: Path):
    edl = json.loads((E / "edl.json").read_text())
    offs = json.loads((E / "offs.json").read_text())["offs"] if (E / "offs.json").exists() else None
    T = {}
    out, t = [], 0.0
    for i, r in enumerate(edl["ranges"]):
        s = r["source"]
        if s not in T:
            T[s] = [w for w in json.loads((E / "transcripts" / f"{s}.json").read_text())["words"] if w.get("type") == "word"]
        o = offs[i] if offs else t
        dur = r["end"] - r["start"]
        for w in T[s]:
            if r["start"] - 0.02 <= w["start"] < r["end"]:
                out.append(dict(text=w["text"], s=o + w["start"] - r["start"], e=min(o + w["end"] - r["start"], o + dur),
                                split=r.get("layout") == "split", rng=i))
        t += dur
    return out


def chunks(ws, maxw=5):
    ch, cur = [], []
    for k, w in enumerate(ws):
        if cur and (len(cur) >= maxw or w["s"] - cur[-1]["e"] > 0.45 or w["rng"] != cur[-1]["rng"] and w["s"] - cur[-1]["e"] > 0.15
                    or w["split"] != cur[-1]["split"]):   # 18.12.2026: split -> konuşan geçişinde altyazı panelde asılı kalmasın
            ch.append(cur); cur = []
        cur.append(w)
        if re.search(r"[.?!]$", w["text"]):
            ch.append(cur); cur = []
    if cur:
        ch.append(cur)
    return ch


def layout(words):
    """iki satıra dengeli böl; her kelimenin (x, satır) konumu"""
    txt = [w["text"].rstrip(".,") if not w["text"].endswith("?") else w["text"] for w in words]
    sp = F.getlength(" ")
    widths = [F.getlength(t) for t in txt]
    best, cut = 1e9, len(txt)
    if sum(widths) + sp * (len(txt) - 1) > 820:   # 18.12.2026: 900 sağ güvenli alanı (120 px) aşıyordu
        for c in range(1, len(txt)):
            a = sum(widths[:c]) + sp * (c - 1); b = sum(widths[c:]) + sp * (len(txt) - c - 1)
            if max(a, b) < best:
                best, cut = max(a, b), c
    lines = [list(range(cut)), list(range(cut, len(txt)))] if cut < len(txt) else [list(range(len(txt)))]
    pos = {}
    for li, ln in enumerate(lines):
        lw = sum(widths[i] for i in ln) + sp * (len(ln) - 1)
        x = (W - lw) / 2
        for i in ln:
            pos[i] = (x, li, widths[i]); x += widths[i] + sp
    return txt, pos, len(lines)


def render(words, active, split, y0, xc=None):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    txt, pos, nl = layout(words)
    if xc is not None:   # 18.12.2026 Stüdyo 2: tahta aralığında altyazı küçülen konuşanın göğsüne ortalanır (--merkez)
        lo = min(p[0] for p in pos.values()); hi = max(p[0] + p[2] for p in pos.values())
        dx = max(66 - lo, min(948 - hi, xc - (lo + hi) / 2))   # gölge payı: sağ 120 px güvenli alan (19.12)
        pos = {i: (p[0] + dx, p[1], p[2]) for i, p in pos.items()}
    d = ImageDraw.Draw(im)
    lh = int(SIZE * 1.3)
    y_top = (y0 if not split else 640) - (nl - 1) * lh / 2
    if active is not None and STIL == "s1":
        x, li, ww = pos[active]
        y = y_top + li * lh
        # 20.10.2026 onaylı stil (referans oguzhan): aktif kelime OPAK açık krem kutu + koyu harf
        box = (240, 236, 228, 255) if not split else (15, 124, 140, 255)
        ImageDraw.Draw(im).rounded_rectangle([x - 10, y + 2, x + ww + 10, y + int(SIZE * 1.21)], 12, fill=box)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    for i, t in enumerate(txt):
        x, li, ww = pos[i]
        y = y_top + li * lh
        if i == active and STIL == "s1":
            d.text((x, y), t, font=F, fill=(22, 24, 26) if not split else (255, 255, 255))
        elif split:
            d.text((x, y), t, font=F, fill=(20, 38, 43))
        else:
            ds.text((x + 2, y + 3), t, font=F, fill=(0, 0, 0, 170 if STIL == "s1" else 215),
                    stroke_width=0 if STIL == "s1" else 2, stroke_fill=(0, 0, 0, 215))  # sert kontur yok, yumuşak gölge (s2: kâğıt üstünde okunsun diye biraz koyu)
            d.text((x, y), t, font=F, fill=(255, 255, 255))
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    out.alpha_composite(im)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edit_dir", type=Path)
    ap.add_argument("-o", type=Path)
    ap.add_argument("--skip", default="", help="altyazı olmayacak aralıklar: 51.5-54.9,63-64")
    ap.add_argument("--words", type=int, default=None, help="grup başına en fazla kelime (s1: 5, s2: 4)")
    ap.add_argument("--stil", default=STIL, choices=["s1", "s2"], help="s1 = Stüdyo 1 kelime kutulu (varsayılan) · s2 = Stüdyo 2 tahta: küçük beyaz, kutusuz, tek satır")
    ap.add_argument("--y", type=float, default=1240)
    ap.add_argument("--end", type=float, help="toplam süre (varsayılan offs end)")
    ap.add_argument("--face", type=Path, help="yüz takibi için video (varsayılan edit/base_t.mp4 ya da base.mp4). Altyazı çenenin altına iner, yüze binmez")
    ap.add_argument("--no-face", action="store_true", help="yüz takibini kapat, sabit --y kullan")
    ap.add_argument("--y-max", type=float, default=1540, help="altyazının inebileceği en alt merkez (Instagram alt arayüzünün üstü)")
    ap.add_argument("--merkez", default="", help="Stüdyo 2: 'a-b:x,...' bu aralıklarda başlayan altyazıların yatay merkezi x (tahta modunda konuşanın göğsü)")
    a = ap.parse_args()
    if a.words is None:
        a.words = 5 if STIL == "s1" else 4
    E = a.edit_dir
    out = a.o or E / "kcap.mov"
    skip = [tuple(map(float, x.split("-"))) for x in a.skip.split(",") if x]
    MERKEZ = [tuple(map(float, r.split("-"))) + (float(x),) for r, x in (m.split(":") for m in a.merkez.split(",") if m)]
    ws = [w for w in words_out(E) if not any(s0 <= w["s"] < s1 for s0, s1 in skip)]
    end = a.end or (json.loads((E / "offs.json").read_text())["end"] if (E / "offs.json").exists() else ws[-1]["e"] + 0.5)
    tmp = Path(tempfile.mkdtemp(prefix="kcap_"))
    Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(tmp / "empty.png")
    seq, t = [], 0.0
    CH = chunks(ws, a.words)
    # 04.11.2026 (Semih: "yazı suratımın ortasında, kalıcı olarak hallet"): her altyazı karesi için çene konumu ölçülür,
    # yazının ÜST kenarı çenenin en az 45 px altında kalır. Yüz bulunamazsa sabit --y.
    fv = None if a.no_face else (a.face or next((E / n for n in ("base_t.mp4", "base.mp4") if (E / n).exists()), None))
    ys, clamp2 = {}, {}
    if fv is not None:
        import cv2, sys as _s
        _s.path.insert(0, str(_B))
        import teeth
        det = teeth.make_detector(); cap = cv2.VideoCapture(str(fv)); lh = int(SIZE * 1.3)
        for ci, ch in enumerate(CH):
            if ch[0]["split"]:
                continue
            chins = []
            for tt in (ch[0]["s"], (ch[0]["s"] + ch[-1]["e"]) / 2, ch[-1]["e"]):
                cap.set(cv2.CAP_PROP_POS_MSEC, tt * 1000); ok, fr = cap.read()
                lm = teeth.landmarks(det, fr) if ok else None
                if lm is not None:
                    chins.append(lm[152][1])
            if chins:
                nl = layout(ch)[2]
                chin = max(chins)
                need = max(a.y, chin + 45 + (nl - 1) * lh / 2)
                cap_ = a.y_max - (nl - 1) * lh / 2   # 18.12.2026: iki satırda alt kenar da güvenli alanda kalsın (y-max merkez sınırı)
                if need > cap_ + 1 and nl > 1 and len(ch) > 1:
                    clamp2[ci] = chin   # §7 güvenli alan: yüz kuralı önce gelir -> bu altyazı tek satırlık parçalara bölünür
                ys[ci] = min(cap_, need)
        if clamp2:   # 18.12.2026: sıkışan iki satırlık altyazıları ikiye böl (tek satır, çenenin altında kalır)
            NC, NY = [], {}
            for ci, ch in enumerate(CH):
                parts = [ch[:(len(ch) + 1) // 2], ch[(len(ch) + 1) // 2:]] if ci in clamp2 else [ch]
                for part in parts:
                    if ci in clamp2:
                        nl = layout(part)[2]
                        NY[len(NC)] = min(a.y_max - (nl - 1) * lh / 2, max(a.y, clamp2[ci] + 45 + (nl - 1) * lh / 2))
                    elif ci in ys:
                        NY[len(NC)] = ys[ci]
                    NC.append(part)
            print(f"  {len(clamp2)} iki satırlık altyazı güvenli alan için tek satıra bölündü")
            CH, ys = NC, NY
        left = [(ch[0]['s'], round(ys[i] - (max(a.y, 0)))) for i, ch in enumerate(CH) if i in ys]
        print(f"yüz takibi: {len(ys)}/{len(CH)} karede altyazı çene altına alındı ({fv.name})")
    for ci, ch in enumerate(CH):
        c0 = ch[0]["s"]
        c1 = CH[ci + 1][0]["s"] if ci + 1 < len(CH) else min(end, ch[-1]["e"] + 0.4)
        c1 = min(c1, ch[-1]["e"] + 0.6)
        c1 = min([c1] + [s0 for s0, s1 in skip if s0 > c0 + 1e-3])   # 18.12.2026: altyazı skip penceresine (hook/kinetic/versus) taşmasın
        if c0 > t + 1e-3:
            seq.append(("empty.png", c0 - t)); t = c0
        for k, w in enumerate(ch):
            s = max(t, w["s"]); e = ch[k + 1]["s"] if k + 1 < len(ch) else c1
            if e - s <= 0.001:
                continue
            fn = f"c{ci:04d}_{k:02d}.png"
            xc = next((float(x) for (s0, s1, x) in MERKEZ if s0 <= ch[0]["s"] < s1), None)
            render(ch, k, ch[0]["split"], ys.get(ci, a.y), xc).save(tmp / fn)
            seq.append((fn, e - t)); t = e
    if end > t:
        seq.append(("empty.png", end - t))
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{tmp / f}'\nduration {d:.4f}\n" for f, d in seq) + f"file '{tmp / seq[-1][0]}'\n")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-vf", "fps=30,format=argb",
                        "-c:v", "qtrle", "-t", f"{end:.3f}", str(out)], capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-1500:]); raise SystemExit(1)
    print(f"{out} | {len(CH)} kare grubu, {len(ws)} kelime, {end:.2f} sn")


if __name__ == "__main__":
    main()
