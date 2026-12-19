"""Base sesini ham kaynaklardan, her klibin GÖRÜNTÜ süresine birebir hizalı yeniden kurar.

Neden (19.12.2026, Semih "ağız ses senkronu bozuk"): render.py her EDL aralığını ayrı AAC ile
kodlayıp concat demuxer (-c copy) ile birleştiriyordu; her birleşimde ses ~21 ms (bir AAC
çerçevesi) geç kalıyor, 31 kesimde sonuna doğru ses dudaktan 0,6 sn geride. Bu araç sesi PCM
olarak örnek-doğru keser (başlangıç = aralık start, uzunluk = o klibin kare sayısı / fps),
uçlara 30 ms fade koyar ve verilen videoya (-c:v copy) bağlar.

Kullanım: python3 ses_onar.py <edit_dir> [--video base.mp4 ...]   (her --video dosyasının sesi değişir)
"""
import argparse, json, subprocess, sys
from pathlib import Path
import numpy as np

SR = 48000


def kare_suresi(p: Path) -> float:
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                        "stream=nb_read_packets,r_frame_rate", "-of", "json", str(p)], capture_output=True, text=True).stdout
    s = json.loads(o)["streams"][0]
    a, b = s["r_frame_rate"].split("/")
    return int(s["nb_read_packets"]) * float(b) / float(a)


def kaynak_bul(E: Path, src: str) -> Path:
    for d in (Path("/root/raw"), E.parent / "raw", E.parent):
        for ext in (".mov", ".MOV", ".mp4"):
            if (d / f"{src}{ext}").exists():
                return d / f"{src}{ext}"
    sys.exit(f"kaynak bulunamadı: {src}")


def pcm_kur(kaynaklar, segs) -> np.ndarray:
    """kaynaklar: [(kaynak_yolu, start)], segs: aynı sırada kesilmiş görüntü klipleri."""
    if len(segs) != len(kaynaklar):
        sys.exit(f"{len(segs)} klip, {len(kaynaklar)} aralık: eşleşmiyor")
    parcalar = []
    for (src, start), sp in zip(kaynaklar, segs):
        d = kare_suresi(Path(sp))
        n = int(round(d * SR))
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.4f}", "-i", str(src),
                              "-t", f"{d + 0.05:.4f}", "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True).stdout
        a = np.frombuffer(raw, np.float32).reshape(-1, 2)[:n].copy()
        if len(a) < n:
            a = np.vstack([a, np.zeros((n - len(a), 2), np.float32)])
        f = int(0.03 * SR); ramp = np.linspace(0, 1, f, dtype=np.float32)[:, None]
        a[:f] *= ramp; a[-f:] *= ramp[::-1]
        parcalar.append(a)
    return np.vstack(parcalar)


def wav_yaz(pcm: np.ndarray, wav: Path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", str(wav)],
                   input=pcm.tobytes(), check=True)


def duzelt(video: Path, kaynaklar, segs):
    """render.py çağırır: concat edilmiş base'in sesini kareye hizalı PCM sesle değiştirir."""
    wav = Path(video).with_name("ses_hizali.wav")
    wav_yaz(pcm_kur(kaynaklar, segs), wav)
    bagla(Path(video), wav)


def ses_kur(E: Path) -> np.ndarray:
    ranges = json.loads((E / "edl.json").read_text())["ranges"]
    segs = sorted((E / "clips_graded").glob("seg_*.mp4"))
    out = pcm_kur([(kaynak_bul(E, r["source"]), float(r["start"])) for r in ranges], segs)
    offs = E / "offs.json"
    if offs.exists():
        o = json.loads(offs.read_text())
        print(f"ses {len(out)/SR:.3f} sn, offs end {o['end']:.3f} sn (fark {1000*(len(out)/SR-o['end']):+.0f} ms)")
    return out


def bagla(video: Path, wav: Path):
    tmp = video.with_suffix(".sesli.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", "-shortest", str(tmp)], check=True)
    tmp.replace(video)
    print(f"  ses bağlandı → {video}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("edit_dir")
    ap.add_argument("--video", action="append", default=[])
    a = ap.parse_args()
    E = Path(a.edit_dir)
    pcm = ses_kur(E)
    wav = E / "ses_hizali.wav"
    wav_yaz(pcm, wav)
    print(f"yazıldı: {wav}")
    for v in a.video:
        bagla(Path(v), wav)
