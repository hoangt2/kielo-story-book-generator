"""Framed pages: a picture that sits on a light page or inside a drawn frame instead of filling the card.

KieloTV plays carousel slides full screen, so such a slide looks broken on a phone (T-khanh-e31,
2026-12-02: 77 of 623 published slides had it). Pillow only, so the generator and the upload script
share one rule.

  framed_sides(path)  how many sides have a light, near-uniform outer band
  looks_framed(path)  3 or more such sides
  fill_card(path)     fix it without a new drawing: crop to the picture and fill the card with a
                      blurred copy. Refuses vignettes (the white is part of the art).
  python3 frame_check.py DIR_OR_FILES...   report (add --fix to fill what can be filled)
"""
import os
import statistics
import sys

from PIL import Image, ImageFilter, ImageOps

BAND = 0.03       # outer 3% of each side
LIGHT = 225       # grey mean above this is "light" (a page, not a scene colour)
SPREAD = 18       # grey spread below this is "uniform" (a page, not a busy scene)
MIN_SIDES = 3     # snow or a white wall makes one or two light sides; a page makes 3-4


def _bands(im):
    w, h = im.size
    bw, bh = max(2, round(w * BAND)), max(2, round(h * BAND))
    return [(0, 0, w, bh), (0, h - bh, w, h), (0, 0, bw, h), (w - bw, 0, w, h)]


def framed_sides(path_or_image):
    """Sides whose outer band is light and near-uniform, measured on a 200 px wide grey copy."""
    im = path_or_image if isinstance(path_or_image, Image.Image) else Image.open(path_or_image)
    im = im.convert("L")
    im = im.resize((200, max(2, round(200 * im.height / im.width))))
    n = 0
    for box in _bands(im):
        px = list(im.crop(box).getdata())
        if statistics.mean(px) > LIGHT and statistics.pstdev(px) < SPREAD:
            n += 1
    return n


def looks_framed(path_or_image):
    return framed_sides(path_or_image) >= MIN_SIDES


def picture_box(im, tol=28):
    """The box around everything that differs from the page colour (the median of the outer band)."""
    g = im.convert("L")
    w, h = g.size
    edge = []
    for box in _bands(g):
        edge += list(g.crop(box).getdata())
    page = statistics.median(edge)
    mask = g.point(lambda v: 1 if abs(v - page) > tol else 0)
    # A row or column belongs to the picture when most of it differs from the page; stray marks,
    # shadows and a floating title outside the picture do not stretch the box.
    px = mask.load()
    rows = [sum(px[x, y] for x in range(w)) / w for y in range(h)]
    ys = _longest_run(rows, 0.25)
    if not ys:
        return None, page
    span = ys[1] - ys[0]
    cols = [sum(px[x, y] for y in range(ys[0], ys[1])) / span for x in range(w)]
    xs = _longest_run(cols, 0.25)
    if not xs:
        return None, page
    return (xs[0], ys[0], xs[1], ys[1]), page


def _longest_run(profile, threshold):
    """(start, end) of the longest stretch where the profile is above threshold, allowing 1% gaps."""
    gap = max(1, len(profile) // 100)
    best, start, last = None, None, None
    for i, f in enumerate(profile + [0.0] * (gap + 1)):
        if f > threshold:
            if start is None or i - last > gap:
                start = i
            last = i
        elif start is not None and i - last > gap:
            if best is None or last + 1 - start > best[1] - best[0]:
                best = (start, last + 1)
            start = None
    return best


def is_vignette(im, box, page, tol=28):
    """True when the picture inside its box still fades into the page at the corners (a spot drawing)."""
    inner = im.convert("L").crop(box)
    w, h = inner.size
    s = max(4, round(min(w, h) * 0.06))
    corners = [(0, 0, s, s), (w - s, 0, w, s), (0, h - s, s, h), (w - s, h - s, w, h)]
    paper = sum(1 for c in corners if abs(statistics.mean(inner.crop(c).getdata()) - page) <= tol)
    return paper >= 2


def outside_is_page(im, box, page, tol=28, share=0.85):
    """True when nearly everything outside the box is plain page, so cropping to the box loses no
    drawing (a light area inside the picture can make the box too small)."""
    g = im.convert("L")
    g = g.resize((200, max(2, round(200 * g.height / g.width))))
    s = 200 / im.width
    x0, y0, x1, y1 = (round(v * s) for v in box)
    px = g.load()
    out = near = 0
    for y in range(g.height):
        for x in range(g.width):
            if x0 <= x < x1 and y0 <= y < y1:
                continue
            out += 1
            near += abs(px[x, y] - page) <= tol
    return out == 0 or near / out >= share


def fill_card(path, out_path=None, keep_original=True):
    """Crop a framed page to its picture and fill the card with a blurred copy of it.

    Returns "filled", "vignette" (left alone: needs a redraw) or "not-framed"."""
    im = Image.open(path).convert("RGB")
    if not looks_framed(im):
        return "not-framed"
    box, page = picture_box(im)
    if not box or not outside_is_page(im, box, page):
        return "vignette"
    # step inside the thin frame line many inset pictures have
    m = max(2, round(min(box[2] - box[0], box[3] - box[1]) * 0.015))
    box = (box[0] + m, box[1] + m, box[2] - m, box[3] - m)
    if is_vignette(im, box, page):
        return "vignette"
    pic = im.crop(box)
    W, H = im.size
    if abs(pic.width / pic.height - W / H) < 0.06 * (W / H):
        card = ImageOps.fit(pic, (W, H), method=Image.LANCZOS)  # same shape: just fill
    else:
        card = ImageOps.fit(pic, (W, H), method=Image.LANCZOS).filter(ImageFilter.GaussianBlur(W * 0.04))
        card = Image.blend(card, Image.new("RGB", card.size, (0, 0, 0)), 0.18)
        fg = ImageOps.contain(pic, (W, H), method=Image.LANCZOS)
        card.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    if keep_original and (out_path is None or out_path == path):
        root, ext = os.path.splitext(path)
        im.save(root + ".framed" + ext)
    card.save(out_path or path)
    return "filled"


def main(argv):
    fix = "--fix" in argv
    paths = []
    for a in (x for x in argv if not x.startswith("--")):
        if os.path.isdir(a):
            d = os.path.join(a, "images") if os.path.isdir(os.path.join(a, "images")) else a
            paths += sorted(os.path.join(d, f) for f in os.listdir(d)
                            if f.startswith("page_") and f.endswith(".png") and ".framed" not in f)
        else:
            paths.append(a)
    bad = 0
    for p in paths:
        n = framed_sides(p)
        if n < MIN_SIDES:
            continue
        bad += 1
        result = fill_card(p) if fix else "framed"
        print(f"{p}: light band on {n} sides -> {result}")
    print(f"{bad} of {len(paths)} pages framed")
    return 1 if bad and not fix else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
