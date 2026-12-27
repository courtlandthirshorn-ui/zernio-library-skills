#!/usr/bin/env python3
"""Render a hook caption (text + color emoji) to a transparent PNG.

usage: hook.py "<text>" out.png [--width 1000] [--size 64]
White bold text, thick black outline, emoji drawn in color, wrapped to width.
"""
import sys, unicodedata
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


def is_emoji(ch):
    o = ord(ch)
    return (0x1F000 <= o <= 0x1FAFF or 0x2600 <= o <= 0x27BF or 0x2B00 <= o <= 0x2BFF
            or o in (0x200D, 0xFE0F) or 0x1F3FB <= o <= 0x1F3FF)


def tokens(text):
    """Split into words; each word is a list of (kind, str) runs."""
    words = []
    for w in text.split(" "):
        runs, cur, kind = [], "", None
        for ch in w:
            k = "e" if is_emoji(ch) else "t"
            if k != kind and cur:
                runs.append((kind, cur)); cur = ""
            kind = k; cur += ch
        if cur:
            runs.append((kind, cur))
        words.append(runs)
    return words


def emoji_img(seq, size, efont):
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), seq, font=efont, embedded_color=True)
    bb = im.getbbox()
    if not bb:
        return Image.new("RGBA", (size, size), (0, 0, 0, 0))
    im = im.crop(bb)
    s = size / max(im.size)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def split_emoji(run):
    """Group an emoji run into individual emoji (keep ZWJ / VS16 / skin tones attached)."""
    out, cur = [], ""
    for ch in run:
        o = ord(ch)
        if cur and not (o in (0x200D, 0xFE0F) or 0x1F3FB <= o <= 0x1F3FF or cur.endswith("\u200d")):
            out.append(cur); cur = ""
        cur += ch
    if cur:
        out.append(cur)
    return out


def render(text, out, width=1000, size=64, stroke=None):
    stroke = stroke or max(4, size // 9)
    font = ImageFont.truetype(FONT, size)
    efont = ImageFont.truetype(EMOJI, 109)
    space = font.getlength(" ")

    def wlen(runs):
        n = 0
        for k, s in runs:
            n += font.getlength(s) if k == "t" else len(split_emoji(s)) * (size * 1.1)
        return n

    lines, cur, curw = [], [], 0
    for w in tokens(text):
        lw = wlen(w)
        if cur and curw + space + lw > width:
            lines.append(cur); cur, curw = [], 0
        cur.append(w); curw += (space if curw else 0) + lw
    if cur:
        lines.append(cur)

    lh = int(size * 1.25)
    pad = stroke + 6
    H = lh * len(lines) + pad * 2
    img = Image.new("RGBA", (width + pad * 2, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        tw = sum(wlen(w) for w in line) + space * (len(line) - 1)
        x = pad + (width - tw) / 2
        y = pad + i * lh
        for wi, w in enumerate(line):
            if wi:
                x += space
            for k, s in w:
                if k == "t":
                    d.text((x, y), s, font=font, fill="white", stroke_width=stroke, stroke_fill="black")
                    x += font.getlength(s)
                else:
                    for e in split_emoji(s):
                        ei = emoji_img(e, int(size * 1.0), efont)
                        img.alpha_composite(ei, (int(x + size * 0.05), int(y + (size - ei.height) / 2 + size * 0.1)))
                        x += size * 1.1
    img.save(out)
    return img.size


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    kw = {}
    if "--width" in a:
        kw["width"] = int(a[a.index("--width") + 1])
    if "--size" in a:
        kw["size"] = int(a[a.index("--size") + 1])
    print(render(a[0], a[1], **kw))
