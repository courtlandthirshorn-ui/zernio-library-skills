#!/usr/bin/env python3
"""Flashbang + reaction GIF outro (streamer clips only).

usage: outro.py base.mp4 reaction.gif final.mp4 [--quote "line"] [--len 1.0]

Appends --len seconds (default 1.0): a white flashbang that fades into the
reaction GIF full screen, with tools/clip/sfx/flashbang.mp3 if present.
--quote draws a short line over the GIF.
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hook as hookmod  # noqa: E402

W, H, FPS, SR = 1080, 1920, 60, 48000
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2"]


def run(cmd):
    subprocess.run(cmd, check=True)


def main():
    a = sys.argv[1:]
    quote, L = None, 1.0
    if "--quote" in a:
        i = a.index("--quote"); quote = a[i + 1]; del a[i:i + 2]
    if "--len" in a:
        i = a.index("--len"); L = float(a[i + 1]); del a[i:i + 2]
    base, gif, final = a
    tmp = tempfile.mkdtemp(prefix="outro_")
    out_tail = os.path.join(tmp, "tail.mp4")

    low = gif.lower()
    inputs = (["-ignore_loop", "0", "-i", gif] if low.endswith(".gif") else
              ["-loop", "1", "-i", gif] if low.endswith((".jpg", ".jpeg", ".png", ".webp")) else
              ["-stream_loop", "-1", "-i", gif])
    fb = os.path.join(HERE, "sfx", "flashbang.mp3")
    have_fb = os.path.exists(fb)
    inputs += ["-i", fb] if have_fb else ["-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=stereo"]
    vf = (f"[0:v]fps={FPS},trim=0:{L:.3f},setpts=PTS-STARTPTS,split[m1][m2];"
          f"[m1]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=25:2,eq=brightness=-0.2[bg];"
          f"[m2]scale={W}:-2[fg];[bg][fg]overlay=0:(H-h)/2,setsar=1,fade=t=in:st=0:d=0.35:color=white[g]")
    last = "g"
    if quote:
        qp = os.path.join(tmp, "q.png")
        hookmod.render(quote, qp, width=960, size=60)
        inputs += ["-loop", "1", "-i", qp]
        vf += ";[g][2:v]overlay=(W-w)/2:H*0.72:shortest=1[gq]"
        last = "gq"
    af = f"[1:a]aresample={SR},aformat=channel_layouts=stereo,apad,atrim=0:{L:.3f},asetpts=PTS-STARTPTS[a]"
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", vf + ";" + af, "-map", f"[{last}]",
         "-map", "[a]", "-t", f"{L:.3f}", *ENC, out_tail])

    body = os.path.join(tmp, "body.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", base, *ENC, body])
    lst = os.path.join(tmp, "l.txt")
    open(lst, "w").write(f"file '{body}'\nfile '{out_tail}'\n")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
         "-movflags", "+faststart", final])
    print(final)


if __name__ == "__main__":
    main()
