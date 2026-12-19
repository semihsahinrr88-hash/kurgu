#!/usr/bin/env python3
"""Sesi ve görüntüyü bozmadan hızlandırma (19.12.2026, Semih onayı: 1,10x "doğal olan").

Kullanım (~/studio içinden):
    python3 hiz.py <proje>/edit                    # edit/final.mp4 -> edit/final_x110.mp4 (1,10x)
    python3 hiz.py <proje>/edit --hiz 1.15         # üst sınır
    python3 hiz.py <proje>/edit --in edit/final.mp4 -o edit/final_x110.mp4
    python3 hiz.py <proje>/edit --kuyruk 2.25       # offs.json yoksa: son 2,25 sn (CTA) hızlanmasın
İki stüdyoda da aynı (Stüdyo 1 ve Stüdyo 2): qa_final + sync_check final.mp4 üzerinde biter, SONRA hiz.py,
SONRA export.py teslim final_x110.mp4 ile.

Nasıl:
- Ses `atempo` (WSOLA, tarayıcıdaki 1,1x oynatma gibi) ile hızlanır: perde/ton korunur. rubberband
  BIRAKILDI (19.12.2026): faz vokoderi sesi 1,5 LU kısıp tepeleri 1,3 dB büyütüyordu (metalik/oda
  sesi), atempo seviyeyi ve tepeyi birebir korur (ölçüm: -14,05 -> -14,04 LUFS, TP -1,40 -> -1,40).
- Görüntü `setpts` + `fps=30` ile aynı oranda hızlanır -> altyazı, kartlar, dudak senkronu birlikte kayar.
- Sondaki donmuş CTA (offs.json 'end' sonrası) HIZLANMAZ: okuma süresi aynı kalır.
- Sonra stüdyo ses zinciri: iki geçişli loudnorm (-14 LUFS) + limiter.
- Kontrol: çıkışın ses zarfı, hızlandırılmış zamana çekilmiş orijinal zarfla karşılaştırılır;
  kayma 1 kareden (33 ms) büyükse HATA (çıkış 1). 19.12 ölçümü: 10 ms.

Sınırlar (Semih 150 kelime/dk konuşuyor):
- 1,10 varsayılan: fark edilmez (~165 kelime/dk, normal Reels temposu).
- 1,15 üst sınır: hâlâ doğal, biraz daha enerjik.
- >1,15 `--zorla` olmadan reddedilir: ton bozulmaz ama nefesler ve "s" sesleri yapaylaşır, acele hissi verir.
"""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def run(cmd):
    subprocess.run(cmd, check=True)


def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "default=nw=1:nk=1", str(f)]))


def env(f):
    a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "16000",
                                               "-f", "f32le", "-"]), np.float32)
    n = len(a) // 160
    return np.sqrt((a[:n * 160].reshape(n, 160) ** 2).mean(1))   # 100 Hz RMS zarfı


def av_kayma_ms(src, out, k, T):
    """Hızlanan bölümde sesin görüntüye göre kayması (ms). Görüntü setpts ile tam k oranında hızlanır;
    ses zarfı orijinalin k'ya ölçeklenmiş zarfıyla örtüşmeli."""
    o, s = env(src), env(out)
    n = min(int(T / k * 100), len(s))
    ref = np.interp(np.arange(n) * k, np.arange(len(o)), o)
    seg = s[:n]

    def corr(L):
        a, b = (ref[:n - L], seg[L:n]) if L >= 0 else (ref[-L:n], seg[:n + L])
        return np.corrcoef(a, b)[0, 1]
    return max(range(-30, 31), key=corr) * 10


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edit")
    ap.add_argument("--hiz", type=float, default=1.10)
    ap.add_argument("--in", dest="src")
    ap.add_argument("-o", "--out")
    ap.add_argument("--kuyruk", type=float, help="sondan hızlanmayacak sn (varsayılan: offs.json 'end' sonrası; Stüdyo 2'de 0)")
    ap.add_argument("--zorla", action="store_true", help=">1,15 hıza izin ver (önerilmez)")
    a = ap.parse_args()

    k = a.hiz
    if k <= 1.0:
        sys.exit("hız 1,0'dan büyük olmalı")
    if k > 1.15 and not a.zorla:
        sys.exit(f"{k:.2f}x önerilmiyor (üst sınır 1,15; nefes ve 's' sesleri yapaylaşıyor). Yine de: --zorla")

    E = Path(a.edit)
    src = Path(a.src) if a.src else E / "final.mp4"
    tag = f"x{round(k * 100):d}"
    out = Path(a.out) if a.out else E / f"final_{tag}.mp4"
    D = dur(src)
    offs = E / "offs.json"
    if a.kuyruk is not None:
        T = D - a.kuyruk
    else:   # Stüdyo 1: donmuş CTA offs.json 'end'de başlar; Stüdyo 2'de end ≈ süre -> tamamı hızlanır
        T = min(json.load(open(offs))["end"], D) if offs.exists() else D
    kuyruk = D - T > 0.05

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        fc = (f"[0:v]trim=0:{T:.4f},setpts=(PTS-STARTPTS)/{k},fps=30[v1];"
              f"[0:a]atrim=0:{T:.4f},asetpts=PTS-STARTPTS,atempo={k}[a1];")
        if kuyruk:
            fc += (f"[0:v]trim=start={T:.4f},setpts=PTS-STARTPTS,fps=30[v2];"
                   f"[0:a]atrim=start={T:.4f},asetpts=PTS-STARTPTS[a2];"
                   f"[v1][a1][v2][a2]concat=n=2:v=1:a=1[v][a]")
        else:
            fc += "[v1]null[v];[a1]anull[a]"
        raw = td / "hiz.mov"
        run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", str(raw)])
        sys.path.insert(0, str(HERE))
        import render
        norm = td / "hiz_n.mp4"
        render.apply_loudnorm_two_pass(raw, norm)
        run(["ffmpeg", "-v", "error", "-y", "-i", str(norm), "-c:v", "copy",
             "-af", "volume=1.2dB,alimiter=limit=0.76:level=false", "-c:a", "aac", "-b:a", "256k", str(out)])

    kayma = av_kayma_ms(src, out, k, T)
    lufs = subprocess.run(["ffmpeg", "-i", str(out), "-af", "ebur128", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    I = [l.split()[1] for l in lufs.splitlines() if l.strip().startswith("I:")]
    print(f"{out}: {k:.2f}x, {D:.1f} -> {dur(out):.1f} sn (CTA kuyruğu {D - T:.2f} sn hızlanmadı), "
          f"{I[-1] if I else '?'} LUFS, ses kayması {kayma} ms")
    if abs(kayma) > 33:
        print("HATA: ses görüntüden 1 kareden fazla kaydı, teslim etme")
        sys.exit(1)


if __name__ == "__main__":
    main()
