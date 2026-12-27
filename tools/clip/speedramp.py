#!/usr/bin/env python3
"""Chipmunk speed ramp + full-screen meme cutaways.

usage: speedramp.py in.mp4 out.mp4 '[[a,b,rate],...]' [--ins '[cutaways]'] [--speed 1.3] [--outro 1.0]

- Plays the clip at --speed (default 1.3x) with pitch raised with it (chipmunk).
- Each [a,b,rate] range (ORIGINAL seconds) plays at that rate instead, e.g. 0.8 or
  0.5 for a super dumb line (voice goes deeper).
- The last --outro seconds (the flashbang/GIF outro) stay at 1x.
- Cutaways: [{"at": t, "meme": file, "sfx": name|file, "dur": 0.6-0.8}], t in
  ORIGINAL seconds. The clip pauses at t, the meme plays FULL SCREEN with its
  sound for dur seconds, then the clip resumes. sfx names resolve to
  tools/clip/sfx/<name>.mp3 (vineboom, fart, fart_long, bruh).
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
SFX = os.path.join(HERE, "sfx")
W, H, FPS, SR = 1080, 1920, 60, 48000
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2"]


def run(cmd):
    subprocess.run(cmd, check=True)


def dur_of(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True, check=True).stdout)


def resolve(p, folders):
    if os.path.isabs(p) and os.path.exists(p):
        return p
    for f in folders:
        for cand in (os.path.join(f, p), os.path.join(f, p + ".mp3"), os.path.join(f, p + ".gif"),
                     os.path.join(f, p + ".mp4"), os.path.join(f, p + ".jpg"), os.path.join(f, p + ".wav")):
            if os.path.exists(cand):
                return cand
    sys.exit(f"can't find {p}")


def piece(src, a, b, rate, out):
    v = f"trim={a:.4f}:{b:.4f},setpts=(PTS-STARTPTS)/{rate}"
    au = f"atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,asetrate={SR}*{rate},aresample={SR}"
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", f"[0:v]{v}[v];[0:a]{au}[a]",
         "-map", "[v]", "-map", "[a]", *ENC, out])


def meme_piece(meme, sfx, dur, out):
    low = meme.lower()
    inp = (["-ignore_loop", "0", "-i", meme] if low.endswith(".gif") else
           ["-loop", "1", "-i", meme] if low.endswith((".jpg", ".jpeg", ".png", ".webp")) else
           ["-stream_loop", "-1", "-i", meme])
    run(["ffmpeg", "-v", "error", "-y", *inp, "-i", sfx, "-filter_complex",
         f"[0:v]fps={FPS},trim=0:{dur:.3f},setpts=PTS-STARTPTS,split[m1][m2];"
         f"[m1]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=25:2,eq=brightness=-0.2[bg];"
         f"[m2]scale={W}:-2[fg];[bg][fg]overlay=0:(H-h)/2,setsar=1[v];"
         f"[1:a]aresample={SR},aformat=channel_layouts=stereo,apad,atrim=0:{dur:.3f},asetpts=PTS-STARTPTS[a]",
         "-map", "[v]", "-map", "[a]", "-t", f"{dur:.3f}", *ENC, out])


def main():
    a = sys.argv[1:]
    def opt(name, default):
        if name in a:
            i = a.index(name); v = a[i + 1]; del a[i:i + 2]; return v
        return default
    ins = json.loads(opt("--ins", "[]"))
    speed = float(opt("--speed", "1.3"))
    outro = float(opt("--outro", "1.0"))
    src, out = a[0], a[1]
    slow = json.loads(a[2]) if len(a) > 2 else []
    total = dur_of(src)
    body_end = max(0.0, total - outro)

    # cut points on the original timeline
    cuts = {0.0, body_end, total}
    for x, y, _ in slow:
        cuts |= {max(0, min(x, total)), max(0, min(y, total))}
    for c in ins:
        cuts.add(max(0, min(float(c["at"]), total)))
    cuts = sorted(cuts)

    def rate_at(t):
        if t >= body_end - 1e-6:
            return 1.0
        for x, y, r in slow:
            if x - 1e-6 <= t < y - 1e-6:
                return float(r)
        return speed

    tmp = tempfile.mkdtemp(prefix="ramp_")
    parts = []
    ins_sorted = sorted(ins, key=lambda c: float(c["at"]))
    folders_m = [os.path.join(HERE, "memes"), os.path.join(REPO, "media", "reacts"), os.path.join(REPO, "media", "gifs"), REPO]
    for i in range(len(cuts) - 1):
        s, e = cuts[i], cuts[i + 1]
        for c in ins_sorted:
            if abs(float(c["at"]) - s) < 1e-6 and not c.get("_done"):
                c["_done"] = True
                p = os.path.join(tmp, f"p{len(parts):03d}.mp4")
                meme_piece(resolve(c["meme"], folders_m), resolve(c["sfx"], [SFX]), float(c.get("dur", 0.7)), p)
                parts.append(p)
        if e - s < 0.02:
            continue
        p = os.path.join(tmp, f"p{len(parts):03d}.mp4")
        piece(src, s, e, rate_at((s + e) / 2), p)
        parts.append(p)
    for c in ins_sorted:  # cutaway exactly at the end
        if not c.get("_done"):
            p = os.path.join(tmp, f"p{len(parts):03d}.mp4")
            meme_piece(resolve(c["meme"], folders_m), resolve(c["sfx"], [SFX]), float(c.get("dur", 0.7)), p)
            parts.append(p)

    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, *ENC, "-movflags", "+faststart", out])
    print(out, f"{dur_of(out):.2f}s from {total:.2f}s, {len(ins)} cutaways")


if __name__ == "__main__":
    main()
