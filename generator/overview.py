"""Overview sheet of the sixteen tooth types, cut from their plates: buccal view, occlusal view and
faciolingual section of each, in arch order.

    python3 -B generator/overview.py PLATES_DIR OUT.png [SCALE] [--font FILE]

PLATES_DIR holds <key>/<key>_plate.png for every type: a build folder or designs/. make_library.py draws the
published overview_16_types.png this way from the build it assembles.
"""
import os, sys, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont
import teeth as TEETH
import render as R
import common as C

NAME = 'overview_16_types.png'
BACK = tuple(int(c * 255 + 0.5) for c in R.BG)
# the right side of each arch from the back to the midline, as the sheet shows it
UPPER = [k for k in reversed(TEETH.ORDER) if TEETH.info(k)['arch'] == 'upper']
LOWER = [k for k in reversed(TEETH.ORDER) if TEETH.info(k)['arch'] == 'lower']


def caption(key):
    """'#1 / #16 third molar': the Universal numbers of the right and left tooth and the type without its arch."""
    i = TEETH.info(key)
    return '#%d / #%d %s' % (i['universal'], i['universal_left'], i['type_name'].split(' ', 1)[1])


def make(src, out, scale=0.5, font_path=None):
    """Draws the sheet from the plates in src and saves it to out; returns its size in pixels."""
    missing = [k for k in TEETH.ORDER if not os.path.exists(os.path.join(src, k, '%s_plate.png' % k))]
    if missing:
        raise SystemExit('%s: plate(s) missing for %s' % (src, ', '.join(missing)))
    path = C.find_font(font_path)
    font, big = ImageFont.truetype(path, 28), ImageFont.truetype(path, 40)
    parts = ('facial', 'occlusal', 'section')
    rows = []
    for title, group in (('Maxillary teeth (right side shown; roots up)', UPPER), ('Mandibular teeth (right side shown; crowns up)', LOWER)):
        cells = [(caption(k), [R.views_of(os.path.join(src, k, '%s_plate.png' % k))[p] for p in parts]) for k in group]
        wide = max(i.width for _, c in cells for i in c) + 50
        tall = [max(c[r].height for _, c in cells) for r in range(len(parts))]
        row = Image.new('RGB', (wide * len(cells), 130 + sum(tall) + 40 * len(parts)), BACK); d = ImageDraw.Draw(row)
        d.text((20, 14), title, fill=(225, 228, 235), font=big)
        for i, (name, c) in enumerate(cells):
            d.text((i * wide + 12, 78), name, fill=R.INK, font=font); y = 130
            for im, h in zip(c, tall):
                row.paste(im, (i * wide + (wide - im.width) // 2, y + (h - im.height) // 2)); y += h + 40
        rows.append(row)
    canvas = Image.new('RGB', (max(r.width for r in rows), sum(r.height for r in rows) + 20 * len(rows)), BACK); y = 0
    for r in rows:
        canvas.paste(r, (0, y)); y += r.height + 20
    canvas = canvas.resize((int(canvas.width * scale), int(canvas.height * scale)), Image.LANCZOS)
    canvas.save(out)
    return canvas.size


def main():
    ap = argparse.ArgumentParser(description='Draws one sheet of all sixteen tooth types (buccal view, occlusal view and '
                                 'faciolingual section of each, in arch order) from their plates. make_library.py draws the '
                                 'published %s this way; use this to look at a build or at designs/.' % NAME)
    ap.add_argument('src', help='folder with <key>/<key>_plate.png for every type (a build folder or designs/)')
    ap.add_argument('out', help='PNG file to write')
    ap.add_argument('scale', nargs='?', type=float, default=0.5, help='scale of the sheet (default 0.5, as published)')
    ap.add_argument('--font', help='TrueType font for the captions (default: Helvetica on macOS; required elsewhere)')
    a = ap.parse_args()
    print(make(a.src, a.out, a.scale, a.font))


if __name__ == '__main__':
    main()
