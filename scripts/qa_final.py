"""Teslim öncesi son kontrol (01.12.2026) — final.mp4 Semih'e gitmeden ÖNCE çalışır.

1) SES: çıkan videoyu yeniden yazıya döker ve şunları arar:
   - tekrar eden kelime (aynı kelime art arda, <1,2 sn)          → kesimde iki kez kalmış
   - çok kısa kelime (<90 ms, 3+ harf)                            → kırpılmış hece şüphesi
   - onaylı metne (master.srt) göre eksik / fazla kelime          → yarım cümle, yutulan kelime
2) GÖRÜNTÜ — Instagram güvenli alanı (1080x1920):
   yazı üstten ≥220, alttan ≥420 px içeride; sağdaki 120 px (alt yarı, düğmeler) ve soldaki 60 px boş.
   - Saydam katmanlar (kcap.mov, sahne .webm'leri) piksel piksel ölçülür.
   - Opak fx parçaları ölçülemez → her cümleden bir kare, güvenli alan çizgileriyle `qa/safe_sheet.jpg`
     (Claude bu sayfaya bakar: yazı çizgi dışında mı, yüzü kapatıyor mu, boş/titreyen kart var mı).

Kullanım:
  python3 qa_final.py <proje>/edit <proje>/edit/final.mp4 [--ref <edit>/master.srt] [--no-audio] [--model large-v3-turbo]
Çıktı: <edit>/qa/qa_report.md + safe_sheet.jpg. Sorun varsa çıkış kodu 1 → düzeltmeden teslim yok.
"""
from __future__ import annotations

import argparse, difflib, json, re, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))

W, H = 1080, 1920
TOP, BOTTOM, LEFT, RIGHT = 220, 420, 60, 120
SAFE = (LEFT, TOP, W - LEFT, H - BOTTOM)  # sağ kenar genelde 60; alt yarıda 120


def norm(t):
    return re.sub(r"[^\wçğıöşü]", "", t.lower().replace("I", "ı").replace("İ", "i"))


def srt_cues(p: Path):
    out = []
    for blk in re.split(r"\n\s*\n", p.read_text(encoding="utf-8").strip()):
        ls = blk.strip().splitlines()
        tl = next((l for l in ls if "-->" in l), None)
        if not tl:
            continue
        def ts(s):
            h, m, r = s.strip().replace(",", ".").split(":")
            return int(h) * 3600 + int(m) * 60 + float(r)
        a, b = tl.split("-->")
        txt = " ".join(ls[ls.index(tl) + 1:])
        out.append((ts(a), ts(b), re.sub(r"<[^>]+>|\{[^}]+\}", "", txt)))
    return out


# ───────────── ses ─────────────
def audio_check(edit: Path, final: Path, ref: Path | None, model: str):
    from transcribe_local import transcribe
    qa = edit / "qa"
    js = transcribe(final, qa, "tr", model, force=True)
    words = [w for w in json.loads(js.read_text())["words"] if w.get("type") == "word"]
    issues = []
    for a, b in zip(words, words[1:]):
        if norm(a["text"]) and norm(a["text"]) == norm(b["text"]) and b["start"] - a["end"] < 1.2:
            issues.append((a["start"], "TEKRAR", f"'{a['text']} {b['text']}'"))
    for w in words:
        if w["end"] - w["start"] < 0.09 and len(norm(w["text"])) >= 3:
            issues.append((w["start"], "KISA", f"'{w['text']}' {1000*(w['end']-w['start']):.0f} ms — kırpılmış hece olabilir"))
    if ref and ref.exists():
        rw = [x for _, _, t in srt_cues(ref) for x in t.split() if norm(x)]
        A, B = [norm(x) for x in rw], [norm(w["text"]) for w in words]
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
            if op == "equal":
                continue
            t = words[min(j1, len(words) - 1)]["start"] if words else 0
            exp, got = " ".join(rw[i1:i2]), " ".join(w["text"] for w in words[j1:j2])
            # Whisper'ın yazım farkları (rakam/hisse kodu) gürültü yapar: tek kelimelik benzer değişimleri atla
            if op == "replace" and i2 - i1 == j2 - j1 == 1 and difflib.SequenceMatcher(None, A[i1], B[j1]).ratio() > 0.6:
                continue
            kind = {"delete": "EKSİK", "insert": "FAZLA", "replace": "FARKLI"}[op]
            issues.append((t, kind, f"beklenen '{exp}' · duyulan '{got}'"))
    return sorted(issues), len(words)


# ───────────── görüntü ─────────────
def alpha_bbox_check(edit: Path, final_dur: float):
    from fx import frames
    layers = []
    k = edit / "kcap.mov"
    if k.exists():
        layers.append((k, 0.0, final_dur))
    edl = edit / "edl.json"
    if edl.exists():
        for o in json.loads(edl.read_text()).get("overlays", []):
            f = edit / o["file"]
            if f.suffix in (".webm", ".mov") and f.exists():
                layers.append((f, float(o.get("start_in_output", 0)), float(o.get("duration", 0))))
    issues = []
    for f, t0, dur in layers:
        bad = None
        for n, a in enumerate(frames(f, W, H, 4, gray_alpha=True)):
            t = t0 + n / 4
            if dur and n / 4 > dur:
                break
            ys, xs = np.nonzero(a > 0.35)
            if not len(ys):
                continue
            x0, y0, x1, y1 = xs.min(), ys.min(), xs.max(), ys.max()
            why = []
            if y0 < TOP: why.append(f"üst {y0}px (<{TOP})")
            if y1 > H - BOTTOM: why.append(f"alt {H - y1}px (<{BOTTOM})")
            if x0 < LEFT: why.append(f"sol {x0}px (<{LEFT})")
            rlim = RIGHT if y1 > H * 0.5 else LEFT
            if x1 > W - rlim: why.append(f"sağ {W - x1}px (<{rlim})")
            if why:
                bad = (t, f"{f.name}: " + ", ".join(why))
                break
        if bad:
            issues.append((bad[0], "GÜVENLİ ALAN", bad[1]))
    return issues


def safe_sheet(final: Path, times, out: Path):
    thumbs = []
    for t in times:
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(final), "-frames:v", "1", "-vf",
                            f"scale={W}:{H}", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
        if not r.stdout:
            continue
        from io import BytesIO
        im = Image.open(BytesIO(r.stdout)).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle([0, 0, W, TOP], fill=(255, 0, 0, 55))
        d.rectangle([0, H - BOTTOM, W, H], fill=(255, 0, 0, 55))
        d.rectangle([0, TOP, LEFT, H - BOTTOM], fill=(255, 0, 0, 55))
        d.rectangle([W - RIGHT, H // 2, W, H - BOTTOM], fill=(255, 0, 0, 55))
        d.rectangle([W - LEFT, TOP, W, H // 2], fill=(255, 0, 0, 55))
        try:
            _d = Path(__file__).resolve().parent
            f = ImageFont.truetype(str(next(p for p in (_d / "fonts", _d.parent / "fonts") if p.exists()) / "JetBrainsMono-Bold.ttf"), 64)
        except Exception:
            f = None
        d.rectangle([0, 0, 300, 90], fill=(0, 0, 0, 200))
        d.text((16, 10), f"{t:.1f} sn", fill=(255, 255, 255), font=f)
        thumbs.append(im.resize((270, 480)))
    if not thumbs:
        return None
    cols = 6
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 270 + (cols + 1) * 8, rows * 480 + (rows + 1) * 8), (30, 30, 30))
    for i, im in enumerate(thumbs):
        sheet.paste(im, (8 + (i % cols) * 278, 8 + (i // cols) * 488))
    sheet.save(out, quality=88)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edit", type=Path)
    ap.add_argument("final", type=Path)
    ap.add_argument("--ref", type=Path)
    ap.add_argument("--no-audio", action="store_true")
    ap.add_argument("--model", default="large-v3-turbo")
    a = ap.parse_args()
    E = a.edit
    qa = E / "qa"; qa.mkdir(parents=True, exist_ok=True)
    ref = a.ref or (E / "master.srt")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(a.final)],
                               capture_output=True, text=True).stdout.strip())
    issues, nw = ([], 0) if a.no_audio else audio_check(E, a.final, ref if ref.exists() else None, a.model)
    issues += alpha_bbox_check(E, dur)
    times = [(s + e) / 2 for s, e, _ in srt_cues(ref)] if ref.exists() else list(np.arange(1.0, dur, 2.5))
    sheet = safe_sheet(a.final, times[:36], qa / "safe_sheet.jpg")
    issues.sort()
    lines = [f"# Son kontrol — {a.final.name}", "",
             f"- Süre {dur:.1f} sn · duyulan kelime {nw}" + (" · ses kontrolü atlandı" if a.no_audio else ""),
             f"- Güvenli alan: üst {TOP} · alt {BOTTOM} · sol {LEFT} · sağ {RIGHT} (alt yarı) px",
             f"- Kare sayfası: {sheet.name if sheet else 'yok'} (kırmızı = yazı girmemeli; yüz kapanıyor mu, kayan/boş kart var mı bak)", ""]
    if issues:
        lines += ["## Sorunlar (düzeltmeden teslim yok)", "", "| sn | tür | ayrıntı |", "|---|---|---|"]
        lines += [f"| {t:.2f} | {k} | {d} |" for t, k, d in issues]
    else:
        lines += ["Otomatik kontrollerde sorun yok. Kare sayfasına yine de göz at."]
    (qa / "qa_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
