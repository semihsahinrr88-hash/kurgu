"""Stüdyo 2 — gerçek fotoğraf çıkartması adayları (Pixabay, Pixabay Content License: ticari kullanım serbest, atıf gerekmez).

Semih 19.12.2026: nesnelerde (altın, petrol varili, uçak, banknot…) çizim değil GERÇEK FOTOĞRAF çıkartması; kavramlarda
(risk, hedef, zaman, kişi) tahta_kit çizimleri. Adaylar storyboard'la Semih'e gösterilir, o seçer.

  python3 foto_cikartma.py "gold bullion" -n 8 -o edit/s2/aday/altin
  → aday_01.png … (indirilmiş görsel), aday_sayfa.jpg (çıkartma önizlemeli numaralı sayfa), kaynak.json (Pixabay id/sayfa/yazar)
Spec'te: {"tip": "cikartma", "resim": "aday/altin/aday_03.png", "x": .., "y": .., "boyut": 240}
Anahtar: ~/.config/borsasemih/pixabay_key (repoya YAZILMAZ). Arama İngilizce daha iyi sonuç verir.
Önce şeffaf (colors=transparent) aranır, yetmezse "isolated white background" fotoğrafları.
"""
from __future__ import annotations

import argparse, json, subprocess, sys, urllib.parse
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tahta_kit import foto_sprite, kagit, font

KEY = Path.home() / ".config/borsasemih/pixabay_key"


def ara(q, n, seffaf=True):
    p = {"key": KEY.read_text().strip(), "q": q, "image_type": "photo", "per_page": max(3, min(200, n * 2)),
         "safesearch": "true", "order": "popular"}
    if seffaf:
        p["colors"] = "transparent"
    else:
        p["q"] = q + " isolated white background"
    r = subprocess.run(["curl", "-s", "--max-time", "30", "https://pixabay.com/api/?" + urllib.parse.urlencode(p)], capture_output=True, text=True)
    return json.loads(r.stdout).get("hits", [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sorgu"); ap.add_argument("-n", type=int, default=8); ap.add_argument("-o", type=Path, required=True)
    a = ap.parse_args()
    a.o.mkdir(parents=True, exist_ok=True)
    hits = ara(a.sorgu, a.n, True)
    if len(hits) < a.n:
        hits += ara(a.sorgu, a.n - len(hits), False)
    kay, ims = [], []
    for h in hits[: a.n]:
        k = len(kay) + 1
        url = h.get("webformatURL")
        ext = ".png" if url.lower().endswith(".png") else ".jpg"
        f = a.o / f"aday_{k:02d}{ext}"
        subprocess.run(["curl", "-s", "--max-time", "60", "-o", str(f), url], check=False)
        if not f.exists() or f.stat().st_size < 1000:
            continue
        kay.append({"dosya": f.name, "pixabay_id": h["id"], "sayfa": h["pageURL"], "yazar": h.get("user"), "etiketler": h.get("tags")})
        try:
            ims.append((k, foto_sprite(str(f), 230)))
        except Exception as e:
            print("atlandı", f.name, e)
    (a.o / "kaynak.json").write_text(json.dumps(kay, ensure_ascii=False, indent=1))
    cols = 4; cw, ch = 330, 320
    rows = max(1, (len(ims) + cols - 1) // cols)
    sh = Image.fromarray(kagit()[: rows * ch, : cols * cw]).convert("RGBA")
    d = ImageDraw.Draw(sh)
    for i, (k, im) in enumerate(ims):
        x, y = (i % cols) * cw, (i // cols) * ch
        sh.alpha_composite(im, (x + (cw - im.width) // 2, y + max(0, (ch - 40 - im.height) // 2)))
        d.text((x + 14, y + 8), str(k), font=font("kalem", 44), fill=(214, 64, 58))
    sh.convert("RGB").save(a.o / "aday_sayfa.jpg", quality=88)
    print(f"{len(kay)} aday → {a.o / 'aday_sayfa.jpg'}")


if __name__ == "__main__":
    main()
