#!/usr/bin/env python3
"""Render a 1080x1920 short from a landscape stream cut.

usage: render.py spec.json

Spec keys (paths absolute):
  src         input mp4 (1920x1080 stream cut)
  out         output mp4
  segments    optional [[a,b],...] seconds in src to keep, joined in order
  layout      stack | cam | square | full
                stack : streamer cam on top, gameplay below (needs cam_rect)
                cam   : 9:16 crop of the frame (IRL), centered or at crop_x
                square: center square on a blurred fill (group shots)
                full  : whole frame fit on a blurred fill
  cam_rect    [x,y,w,h] of the webcam in the source frame (stack)
  cam_h       height of the cam panel in the output (stack, default 760)
  crop_x      left edge of the gameplay / 9:16 crop in source pixels
  hook        hook text (emoji ok); drawn the whole clip
  hook_y      top of the hook block in output pixels
  hook_size   font size (default 64)
  bleep       [[a,b],...] seconds in the OUTPUT timeline to beep out
  transcript  optional WhisperX json of the joined cut: curse words get bleeped
  no_captions accepted for compatibility (word captions are never drawn)
"""
import json, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hook as hookmod  # noqa: E402

W, H = 1080, 1920
CURSES = re.compile(r"^(f+u+c+k\w*|motherf\w*|shit\w*|bullshit|bitch\w*|ass(hole)?s?|dick\w*|"
                    r"pussy|cunt\w*|damn\w*|goddamn\w*|n+i+g+g+\w*|fag\w*|retard\w*|bastard\w*|whore\w*|"
                    r"slut\w*|cock\w*|wtf|stfu)$", re.I)


def run(cmd):
    subprocess.run(cmd, check=True)


def probe_dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                 "csv=p=0", p], capture_output=True, text=True, check=True).stdout)


def curse_ranges(transcript):
    d = json.load(open(transcript))
    out = []
    for seg in d.get("segments", []):
        for w in seg.get("words", []):
            word = re.sub(r"[^a-z']", "", w.get("word", "").lower())
            if "start" in w and CURSES.match(word or "-"):
                out.append([max(0, w["start"] - 0.03), w["end"] + 0.03])
    return out


def join_segments(src, segments, tmp):
    if not segments:
        return src
    parts = []
    for i, (a, b) in enumerate(segments):
        p = os.path.join(tmp, f"seg{i}.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", src, "-t", str(b - a), "-c:v", "libx264",
             "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-r", "60", "-c:a", "aac", "-b:a", "192k",
             "-ar", "48000", "-ac", "2", p])
        parts.append(p)
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    j = os.path.join(tmp, "joined.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", j])
    return j


def video_filter(s):
    lay = s.get("layout", "stack")
    if lay == "stack":
        cx, cy, cw, ch = s["cam_rect"]
        camh = int(s.get("cam_h", 760))
        gh = H - camh
        gw = round(1080 * W / gh / 2) * 2  # source width that fills W x gh at source height 1080
        gw = min(gw, 1920)
        gx = s.get("crop_x", (1920 - gw) // 2)
        gx = max(0, min(gx, 1920 - gw))
        return (f"[0:v]split=2[c][g];"
                f"[c]crop={cw}:{ch}:{cx}:{cy},scale={W}:{camh}:force_original_aspect_ratio=increase,"
                f"crop={W}:{camh}[cam];"
                f"[g]crop={gw}:1080:{gx}:0,scale={W}:{gh}[game];"
                f"[cam][game]vstack=inputs=2,setsar=1[base]")
    if lay == "cam":
        cw = 608
        x = s.get("crop_x", (1920 - cw) // 2)
        x = max(0, min(x, 1920 - cw))
        return f"[0:v]crop={cw}:1080:{x}:0,scale={W}:{H},setsar=1[base]"
    fg = "crop=1080:1080:420:0,scale=1080:1080" if lay == "square" else "scale=1080:-2"
    if lay == "square" and "crop_x" in s:
        fg = f"crop=1080:1080:{s['crop_x']}:0,scale=1080:1080"
    return (f"[0:v]split=2[b][f];[b]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
            f"boxblur=30:3,eq=brightness=-0.15[bg];[f]{fg}[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[base]")


def main():
    s = json.load(open(sys.argv[1]))
    tmp = tempfile.mkdtemp(prefix="render_")
    src = join_segments(s["src"], s.get("segments"), tmp)
    dur = probe_dur(src)

    vf = video_filter(s)
    inputs = ["-i", src]
    vlast = "base"
    if s.get("hook"):
        hp = os.path.join(tmp, "hook.png")
        hookmod.render(s["hook"], hp, width=980, size=int(s.get("hook_size", 64)))
        inputs += ["-loop", "1", "-i", hp]
        y = int(s.get("hook_y", 120))
        vf += f";[base][1:v]overlay=(W-w)/2:{y}:shortest=1[v]"
        vlast = "v"

    bleeps = list(s.get("bleep", []))
    if s.get("transcript"):
        rs = curse_ranges(s["transcript"])
        if s.get("segments"):  # transcript is in src time: map onto the joined timeline
            mapped, off = [], 0.0
            for a, b in s["segments"]:
                mapped += [[off + max(x, a) - a, off + min(y, b) - a] for x, y in rs if y > a and x < b]
                off += b - a
            rs = mapped
        bleeps += rs
    if bleeps:
        en = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in bleeps)
        af = (f"[0:a]volume=0:enable='{en}'[mut];"
              f"sine=f=1000:sample_rate=48000:d={dur:.3f},volume=0.35,volume=0:enable='not({en})'[bp];"
              f"[mut][bp]amix=inputs=2:duration=first:normalize=0[a]")
    else:
        af = "[0:a]anull[a]"

    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", vf + ";" + af, "-map", f"[{vlast}]",
         "-map", "[a]", "-t", f"{dur:.3f}", "-r", "60", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", s["out"]])
    print(s["out"], f"{dur:.2f}s", f"bleeps={len(bleeps)}")


if __name__ == "__main__":
    main()
