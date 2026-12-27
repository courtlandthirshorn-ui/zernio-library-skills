#!/usr/bin/env python3
"""Find the loudest moments of a Twitch VOD (yelling = reactions).
usage: scout.py <vod_id> [top=15] [gap_s=120]
Downloads Audio_Only once to media/source/<vod>.m4a, prints top loudness peaks
(3s RMS window) spaced gap_s apart, as seconds and h:mm:ss."""
import os, subprocess, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
vod = sys.argv[1]; top = int(sys.argv[2]) if len(sys.argv) > 2 else 15; gap = float(sys.argv[3]) if len(sys.argv) > 3 else 120
src = os.path.join(ROOT, "media", "source", f"{vod}.m4a")
if not os.path.exists(src):
    os.makedirs(os.path.dirname(src), exist_ok=True)
    subprocess.run([sys.executable, os.path.join(HERE, "vodcut.py"), vod, "Audio_Only", "0", "99999", src, "--copy"], check=True)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                     capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
sec = a[: len(a) // 8000 * 8000].reshape(-1, 8000)
rms = np.sqrt((sec ** 2).mean(1)); win = np.convolve(rms, np.ones(3) / 3, "same")
db = 20 * np.log10(win + 1e-6); base = np.median(db)
order = np.argsort(-db); picked = []
for t in order:
    if all(abs(t - p) > gap for p in picked):
        picked.append(t)
    if len(picked) >= top: break
for t in sorted(picked):
    print(f"{t:6d}s  {t//3600}:{t%3600//60:02d}:{t%60:02d}  +{db[t]-base:.1f}dB")
