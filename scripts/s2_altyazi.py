"""Stüdyo 2 altyazısı tek komutta (25.12.2026) — SKILL §9e'deki elle yapılan iki geçişin yerine.

Video aralıklarında (hook/kapanış) altyazı çenenin altında, tahta aralıklarında konuşanın başının üstündeki bantta
durur; iki katman tek kcap.mov'da birleşir.

  python3 s2_altyazi.py <edit> --face edit/s2_stage1.mp4 --tahta 7.2-36.7:895 [--tahta a-b:y] -o edit/kcap.mov
--tahta: tahta aralığı ve altyazı y'si (y = alın − 250; alın değerini tahta.py yazdırır).
"""
from __future__ import annotations
import argparse, json, subprocess, sys
from pathlib import Path

B = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edit_dir", type=Path)
    ap.add_argument("--face", type=Path, required=True)
    ap.add_argument("--tahta", action="append", required=True, help="a-b:y")
    ap.add_argument("--words", default="3")
    ap.add_argument("--y-max", default="1420")
    ap.add_argument("--gizle", action="append", default=[], help="a-b: konuşan küçülürken/büyürken tahta altyazısını gizle (yoksa alnına biner); giriş 0,45 sn, çıkış 0,4 sn")
    ap.add_argument("--video-y", help="video aralığında sabit en üst y (uzun sakalda çene ölçümü yetmez: sakal ucunun altını ver, ör. 1470)")
    ap.add_argument("-o", type=Path, required=True)
    a = ap.parse_args()
    ar = sorted((float(r.split("-")[0]), float(r.split("-")[1]), float(y)) for r, y in (t.split(":") for t in a.tahta))
    end = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(a.face)],
                               capture_output=True, text=True, check=True).stdout)
    k = [sys.executable, str(B / "kcap.py"), str(a.edit_dir), "--stil", "s2", "--words", a.words, "--end", f"{end:.3f}"]
    f = lambda xs: ",".join(f"{s:.3f}-{e:.3f}" for s, e in xs if e - s > 0.01)
    kat = []

    def gecis(ad, skip, *ek):
        p = a.o.with_name(f"{a.o.stem}_{ad}.mov")
        subprocess.run([*k, "--skip", f(skip), "-o", str(p), *ek], check=True); kat.append(p)

    import os
    os.environ["KCAP_STIL"] = "s2"; sys.path.insert(0, str(B)); import kcap
    ws = kcap.words_out(a.edit_dir)
    ic = lambda w: any(s <= w["s"] < e for s, e, _ in ar)
    if any(not ic(w) for w in ws):
        gecis("video", [(s, e) for s, e, _ in ar], "--face", str(a.face), "--y-max", a.video_y or a.y_max, *(["--y", a.video_y] if a.video_y else []))
    for i, (s, e, y) in enumerate(ar):
        if any(s <= w["s"] < e for w in ws):
            gecis(f"tahta{i}", [(0, s), (e, end + 1)], "--no-face", "--y", str(y))
    if not kat:
        raise SystemExit("altyazılanacak kelime yok")
    son, fc = "[0:v]", []
    giz = "+".join(f"between(t,{x.split('-')[0]},{x.split('-')[1]})" for x in a.gizle)
    for i in range(1, len(kat)):
        g = f"[{i}:v]"
        if giz:
            fc.append(f"{g}format=argb,colorchannelmixer=aa=0:enable='{giz}'[g{i}]"); g = f"[g{i}]"
        fc.append(f"{son}{g}overlay=format=auto[k{i}]"); son = f"[k{i}]"
    fc.append(f"{son}format=argb[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *sum((["-i", str(p)] for p in kat), []), "-filter_complex", ";".join(fc),
                    "-map", "[v]", "-c:v", "qtrle", str(a.o)], check=True)
    for p in kat:
        p.unlink()
    print(f"{a.o} | {len(kat)} geçiş, {len(ar)} tahta aralığı")


if __name__ == "__main__":
    main()
