#!/usr/bin/env python3
"""Cut a time range out of a Twitch VOD without downloading the whole thing.

usage: vodcut.py <vod_url_or_id> <quality> <start_s> <end_s> <out.mp4> [--copy]

quality is a yt-dlp format id such as 1080p60, 720p60, 360p (Twitch names vary
per VOD; run yt-dlp -F to see them). Fetches only the HLS segments that cover
the range with curl (ffmpeg can't reach the CDN through the proxy), joins them,
then trims exactly. --copy keeps the original encode (fast, keyframe-loose);
default re-encodes libx264 crf16 + aac 192k for a frame-exact cut.
"""
import os, re, shutil, subprocess, sys, tempfile, urllib.parse

VENV_BIN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".venv", "bin")
YTDLP = shutil.which("yt-dlp", path=VENV_BIN) or shutil.which("yt-dlp") or "yt-dlp"


def sh(cmd, **kw):
    return subprocess.run(cmd, check=True, text=True, capture_output=True, **kw).stdout


def curl(url, out=None):
    cmd = ["curl", "-sSfL", "--retry", "4", "--retry-delay", "2", url]
    if out:
        subprocess.run(cmd + ["-o", out], check=True)
        return None
    return sh(cmd)


def main():
    a = sys.argv[1:]
    copy = "--copy" in a
    a = [x for x in a if x != "--copy"]
    if len(a) != 5:
        sys.exit(__doc__)
    vod, quality, start, end, out = a
    start, end = float(start), float(end)
    if vod.isdigit():
        vod = f"https://www.twitch.tv/videos/{vod}"
    m3u8 = sh([YTDLP, "--no-warnings", "-f", quality, "-g", vod]).strip().splitlines()[0]
    base = m3u8.rsplit("/", 1)[0] + "/"
    pl = curl(m3u8)

    init, segs, t = None, [], 0.0
    dur = None
    for line in pl.splitlines():
        line = line.strip()
        if line.startswith("#EXT-X-MAP:"):
            init = urllib.parse.urljoin(base, re.search(r'URI="([^"]+)"', line).group(1))
        elif line.startswith("#EXTINF:"):
            dur = float(line[8:].split(",")[0])
        elif line and not line.startswith("#") and dur is not None:
            segs.append((t, dur, urllib.parse.urljoin(base, line)))
            t += dur
            dur = None
    pick = [s for s in segs if s[0] + s[1] > start and s[0] < end]
    if not pick:
        sys.exit(f"range {start}-{end} is outside the VOD (length {t:.0f}s)")
    offset = start - pick[0][0]
    ext = ".mp4" if init else ".ts"

    tmp = tempfile.mkdtemp(prefix="vodcut_")
    try:
        joined = os.path.join(tmp, "joined" + ext)
        with open(joined, "wb") as j:
            if init:
                p = os.path.join(tmp, "init.mp4")
                curl(init, p)
                j.write(open(p, "rb").read())
            for i, (_, _, url) in enumerate(pick):
                p = os.path.join(tmp, f"s{i:05d}{ext}")
                curl(url, p)
                j.write(open(p, "rb").read())
        enc = ["-c", "copy"] if copy else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
                                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k"]
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{offset:.3f}", "-i", joined,
                        "-t", f"{end - start:.3f}", *enc, "-movflags", "+faststart", out], check=True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(out)


if __name__ == "__main__":
    main()
