"""Render a child's handwriting to PNG sheets for grading.
python3 tools/render_ink.py /path/gakushu-data/data/w2026-10-12-t.json outdir
Each image shows one answer box labelled with its item id (the part after '__').
An ink item with "fig" (figure as the background of the box) is drawn on top of that figure (needs: pip install cairosvg)."""
import json, sys, os, re, io
from PIL import Image, ImageDraw
d = json.load(open(sys.argv[1], encoding='utf8')); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
FIGS = {}   # item id -> (svg, h) for ink items whose writing box has a figure behind it
m = re.match(r'w(\d{4}-\d\d-\d\d)-(\w+)\.json$', os.path.basename(sys.argv[1]))
wf = m and os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'weeks', m.group(1) + '.json')
if wf and os.path.exists(wf):
    wk = json.load(open(wf, encoding='utf8'))
    task = wk.get('test') if m.group(2) == 't' else (wk['days'][int(m.group(2)) - 1] if m.group(2).isdigit() and int(m.group(2)) <= len(wk.get('days', [])) else None)
    for s_ in (task or {}).get('sections', []):
        for it in s_.get('items', []):
            if it.get('k') == 'ink' and isinstance(it.get('fig'), str): FIGS[it['id']] = (it['fig'], it.get('h', 460))
def figimg(svg, w, h):
    try:
        import cairosvg
        return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode('utf8'), output_width=w, output_height=h))).convert('RGB')
    except Exception as e:
        print('figure not drawn:', e); return None
tiles = []
for key in sorted(d.get('ink', {})):
    st = [list(map(int, s.split(','))) for s in d['ink'][key].get('s', []) if s]
    if not st: continue
    mx = max(max(s[0::2]) for s in st); my = max(max(s[1::2]) for s in st)
    ik = key.split('__')[1]; fg = FIGS.get(ik) or (FIGS.get(ik[:-2]) if ik.endswith('.r') else None)
    if fg: my = max(my, fg[1] - 40)
    sc = 0.9 if (my > 700 or fg) else 0.45
    w, h = int(1000 * sc), int((my + 40) * sc) + 24
    im = Image.new('RGB', (w, h), 'white'); g = ImageDraw.Draw(im)
    if fg:
        bg = figimg(fg[0], w, int(fg[1] * sc))
        if bg: im.paste(bg, (0, 22))
    for s in st:
        pts = [(s[i] * sc, s[i + 1] * sc + 22) for i in range(0, len(s), 2)]
        if len(pts) == 1: g.ellipse([pts[0][0] - 2, pts[0][1] - 2, pts[0][0] + 2, pts[0][1] + 2], fill='black')
        else: g.line(pts, fill='black', width=3)
    g.text((4, 4), key.split('__')[1] + '  (%d strokes)' % len(st), fill=(200, 0, 0)); g.rectangle([0, 0, w - 1, h - 1], outline=(190, 190, 190))
    tiles.append(im)
# pack tiles into sheets about 1400px tall
sheet, y, n = [], 0, 0
def flush():
    global sheet, y, n
    if not sheet: return
    W = max(t.width for t in sheet); S = Image.new('RGB', (W, sum(t.height for t in sheet)), 'white'); yy = 0
    for t in sheet: S.paste(t, (0, yy)); yy += t.height
    n += 1; S.save(os.path.join(out, 'sheet%02d.png' % n)); sheet, y = [], 0
for t in tiles:
    if y + t.height > 1400: flush()
    sheet.append(t); y += t.height
flush(); print(n, 'sheets,', len(tiles), 'boxes ->', out)
