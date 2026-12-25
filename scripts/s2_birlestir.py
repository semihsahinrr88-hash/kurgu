"""Stüdyo 2 birleştirme — base kurgunun üstüne tahta segmentleri + altyazı + kalem/kâğıt sesleri + loudnorm.

İki aşama (altyazı yüz takibini tahta yerleşmiş görüntüden yapsın diye):
  1) python3 s2_birlestir.py goruntu <edit> --base edit/base_t.mp4 --seg edit/s2/tahta1.mp4@12.40 [--seg ...] -o edit/s2_stage1.mp4
  2) python3 kcap.py <edit> --stil s2 --face edit/s2_stage1.mp4 --merkez "12.4-40.1:760" -o edit/kcap.mov
  3) python3 s2_birlestir.py bitir <edit> --stage1 edit/s2_stage1.mp4 --kcap edit/kcap.mov [--cues edit/sfx_cues.json] -o edit/final.mp4
`bitir` edit/s2/*.sfx.json dosyalarını (tahta.py yazar) otomatik toplar; ek efektler (hook bası, pop…) --cues ile.
Segment zamanı = tahta.py'ye verilen --at (offs.json çıktı zamanı). Ses base'ten gelir (dokunulmaz).
"""
from __future__ import annotations

import argparse, json, subprocess, sys
from pathlib import Path

_B = Path(__file__).resolve().parent
sys.path.insert(0, str(_B))


def sure(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    return float(r.stdout.strip())


def goruntu(a):
    segs = []
    for s in a.seg:
        f, t = s.rsplit("@", 1)
        segs.append((Path(f), float(t)))
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(a.base)]
    fc, last = [], "[0:v]"
    for i, (f, t) in enumerate(segs, 1):
        cmd += ["-i", str(f)]
        d = sure(f)
        fc.append(f"[{i}:v]setpts=PTS-STARTPTS+{t:.3f}/TB[s{i}]")
        # 25.12.2026: 30 fps segmentin son karesi 60 fps base'te 1-2 kare erken bitiyor, araya çıplak base (tam ekran konuşan)
        # parlıyordu. Son kare tekrarlanır ve pencere bir sonraki segmente kadar uzar (boşluk 0,08 sn'den kısaysa).
        nx = min((t2 for _, t2 in segs if t2 > t + 0.01), default=1e9)
        son = nx if -0.08 < nx - (t + d) < 0.08 else t + d + (0.08 if nx > 1e8 else 0)
        fc.append(f"{last}[s{i}]overlay=eof_action=repeat:enable='between(t,{t - 0.004:.3f},{son - 0.005:.3f})'[v{i}]")
        last = f"[v{i}]"
    cmd += ["-filter_complex", ";".join(fc) if fc else "[0:v]null[v0]", "-map", last if fc else "[v0]", "-map", "0:a",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "copy", str(a.o)]
    subprocess.run(cmd, check=True)
    print(f"{a.o} | {len(segs)} tahta segmenti")


def bitir(a):
    E = Path(a.edit_dir)
    st2 = a.o.with_name("s2_stage2.mp4")
    if a.kcap:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(a.stage1), "-i", str(a.kcap), "-filter_complex",
                        "[0:v][1:v]overlay=eof_action=pass[v]", "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "copy", str(st2)], check=True)
    else:
        st2 = a.stage1
    cues = []
    for j in sorted((E / "s2").glob("*.sfx.json")):
        cues += json.loads(j.read_text())
    if a.cues and Path(a.cues).exists():
        cues += json.loads(Path(a.cues).read_text())
    # kalem/kâğıt izi konuşmaya göre ayarlanır: aktif RMS = konuşma aktif RMS + goreli_db (varsayılan -10 dB)
    if any("goreli_db" in c for c in cues):
        kon = aktif_rms(st2)
        for c in cues:
            if "goreli_db" in c and "db" not in c:
                c["db"] = round(kon + min(float(c.pop("goreli_db")), KALEM_DB) - aktif_rms(c["file"]), 1)
                print(f"  {Path(c['file']).name}: {c['db']:+.1f} dB (konuşma {kon:.1f} dBFS)")
    st3 = a.o.with_name("s2_stage3.mp4")
    if cues:
        # 19.12.2026 (Semih: "kalem sesi sesimi bastırmış"): kalem izi konuşmanın 18 dB altına çekilir, tizleri kısılır
        # ve konuşma varken sidechain ile ayrıca bastırılır (duraklamalarda duyulur, cümle üstünde kaybolur).
        _tmpjson(cues, E)
        iz = a.o.with_name("s2_kalem_izi.wav")
        _iz_yaz(cues, st2, iz)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(st2), "-i", str(iz), "-filter_complex",
                        "[0:a]aresample=48000,asplit=2[k][sc];[1:a]aresample=48000,highshelf=f=4500:g=-7,lowpass=f=9000[s];"
                        "[s][sc]sidechaincompress=threshold=0.015:ratio=8:attack=8:release=260:makeup=1[d];"
                        "[k][d]amix=inputs=2:normalize=0:duration=first[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", str(st3)], check=True)
    else:
        st3 = st2
    try:
        sys.path.insert(0, str(Path.home() / "studio"))
        import render
        ok = render.apply_loudnorm_two_pass(Path(st3), Path(a.o))
    except Exception as e:
        print("render.apply_loudnorm_two_pass yok, tek geçiş:", e); ok = False
    if not ok:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(st3), "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-c:v", "copy",
                        "-c:a", "aac", "-b:a", "256k", str(a.o)], check=True)
    print(f"{a.o} | {len(cues)} ses cue'su")


KALEM_DB = -18.0   # 19.12.2026: -10 konuşmayı bastırıyordu (Kaç Lot videosu)


def _iz_yaz(cues, ref, out):
    import numpy as np, wave
    SR = 48000
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ref)],
                               capture_output=True, text=True).stdout.strip())
    N = int(dur * SR) + SR; mix = np.zeros(N, np.float32)
    for c in cues:
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(c["file"]), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                                         capture_output=True).stdout, np.float32) * (10 ** (float(c.get("db", 0)) / 20))
        i = int(float(c["t"]) * SR); x = x[: max(0, N - i)]; mix[i:i + len(x)] += x
    pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


def aktif_rms(p):
    import numpy as np
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", "48000", "-f", "f32le", "-"],
                                     capture_output=True).stdout, np.float32)
    w = 4800; n = len(x) // w
    r = np.sqrt((x[:n * w].reshape(n, w) ** 2).mean(1)); r = r[r > r.max() * 0.15]
    return float(20 * np.log10(np.sqrt((r ** 2).mean()) + 1e-9))


def _tmpjson(cues, E):
    p = E / "s2_cues_tum.json"
    p.write_text(json.dumps(cues, indent=1))
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("asama", choices=["goruntu", "bitir"])
    ap.add_argument("edit_dir")
    ap.add_argument("--base", type=Path)
    ap.add_argument("--seg", action="append", default=[], help="dosya.mp4@çıktı_saniyesi")
    ap.add_argument("--stage1", type=Path)
    ap.add_argument("--kcap", type=Path)
    ap.add_argument("--cues", type=Path)
    ap.add_argument("-o", type=Path, required=True)
    a = ap.parse_args()
    goruntu(a) if a.asama == "goruntu" else bitir(a)


if __name__ == "__main__":
    main()
