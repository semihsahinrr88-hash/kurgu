"""Konuşanı arka plandan ayırma (alfa maskesi) — Robust Video Matting (RVM, mobilenetv3, ONNX, CPU, ücretsiz).

hyperframes remove-background'dan hızlı (720 px'te ~180 ms/kare, 30 sn ≈ 3 dk) ve zamansal olarak kararlı
(önceki karelerin durumunu taşır, saç kenarı titremez). Stüdyo 2'nin tahta modunda kullanılır (18.12.2026).

  python3 kesit.py seg.mp4 [-o seg.alfa.mkv] [--genislik 720]
Çıktı: gri (tek kanal) ffv1 mkv, maske çözünürlüğünde (okurken ffmpeg ile büyütülür). Önbellek: dosya varsa
ve kaynaktan yeniyse tekrar üretilmez.
Model: ~/studio/models/rvm_mobilenetv3_fp32.onnx (setup.sh indirir; kaynak github.com/PeterL1n/RobustVideoMatting, GPL-3.0)
"""
from __future__ import annotations

import argparse, os, subprocess, sys, time
from pathlib import Path

import numpy as np

MODEL_ADAY = [Path.home() / "studio/models/rvm_mobilenetv3_fp32.onnx",
              Path(__file__).resolve().parent.parent / "models/rvm_mobilenetv3_fp32.onnx"]
DOLDUR = float(os.environ.get("KESIT_DOLDUR", 0))   # 0-1: karenin bu yüksekliğinden aşağısı (ör. 0.77)
URL = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx"


def model_yolu() -> Path:
    for p in MODEL_ADAY:
        if p.exists() and p.stat().st_size > 1e6:
            return p
    p = MODEL_ADAY[0]; p.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["curl", "-sSL", "-o", str(p), URL], check=True)
    return p


def _probe(path):
    import json
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "json", str(path)], capture_output=True, text=True)
    s = json.loads(r.stdout)["streams"][0]
    return int(s["width"]), int(s["height"])


def alfa_uret(seg: Path, out: Path | None = None, genislik=720, fps=30) -> Path:
    import onnxruntime as ort
    seg = Path(seg)
    out = Path(out) if out else seg.with_suffix(".alfa.mkv")
    if out.exists() and out.stat().st_mtime >= seg.stat().st_mtime and out.stat().st_size > 1000:
        return out
    W0, H0 = _probe(seg)
    w = genislik; h = int(round(H0 * w / W0 / 2) * 2)
    so = ort.SessionOptions(); so.intra_op_num_threads = os.cpu_count() or 2
    s = ort.InferenceSession(str(model_yolu()), so, providers=["CPUExecutionProvider"])
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(seg), "-vf", f"fps={fps},scale={w}:{h}", "-pix_fmt", "rgb24",
                           "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    tmp = out.with_suffix(".tmp.mkv")
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{w}x{h}", "-r", str(fps),
                           "-i", "-", "-c:v", "ffv1", str(tmp)], stdin=subprocess.PIPE)
    rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4
    dr = np.array([0.4], np.float32)
    n, t0 = 0, time.time()
    sz = w * h * 3
    while True:
        b = rd.stdout.read(sz)
        if len(b) < sz:
            break
        x = np.frombuffer(b, np.uint8).reshape(h, w, 3).astype(np.float32).transpose(2, 0, 1)[None] / 255
        _, pha, *rec = s.run(None, {"src": x, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": dr})
        a = pha[0, 0]
        a = np.clip((a - 0.06) / 0.88, 0, 1)   # yarı saydam sisi at, kenar yumuşak kalsın
        if DOLDUR:   # elde tutulan mikrofon/tüy maskede delik açıyordu: bu satırın altında gövdenin iki ucu arası dolu kabul edilir
            y0 = int(DOLDUR * h); g = a[y0:] > 0.5; ilk = np.argmax(g, 1); son = g.shape[1] - np.argmax(g[:, ::-1], 1); xs = np.arange(g.shape[1])[None]
            ic = (xs >= ilk[:, None]) & (xs < son[:, None]) & g.any(1)[:, None]; r = np.clip(np.arange(h - y0) / (0.03 * h), 0, 1)[:, None]
            a = a.copy(); a[y0:] = np.maximum(a[y0:], ic * r)
        wr.stdin.write((a * 255).astype(np.uint8).tobytes()); n += 1
    rd.wait(); wr.stdin.close(); wr.wait()
    tmp.replace(out)
    print(f"kesit: {n} kare, {(time.time() - t0) / max(n, 1) * 1000:.0f} ms/kare → {out.name}", flush=True)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("seg", type=Path)
    ap.add_argument("-o", type=Path)
    ap.add_argument("--genislik", type=int, default=720)
    a = ap.parse_args()
    print(alfa_uret(a.seg, a.o, a.genislik))
