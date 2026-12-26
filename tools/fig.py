"""Figures for week files (the "fig" field). Every function returns an SVG string.

Where a figure can go:
  section  {"h":…, "fig": svg, "figAlt": "説明"}                    → shown under the note/passage
  item     {"k":"choice"|"fill"|"long", …, "fig": svg, "figAlt": …}  → shown under the question
  ink      {"k":"ink", "id":…, "q":…, "h": H, "fig": svg, "model":…} → the figure is the BACKGROUND of the
           writing box, so the child writes numbers or draws lines on it. Make the svg with width 1000 and
           height H (the same h as the item), e.g. line_graph(..., h=H) or cuboid(..., h=H).
Figure lines are blue-gray and text is dark blue, so the child's black ink stands out (also for the AI check).
Keep text inside figures to numbers, units and short labels (no furigana inside a figure; use KNOWN kanji or kana).
Usage: import sys; sys.path.insert(0, 'tools'); from fig import line_graph, cuboid, grid, cube_net
"""
from xml.sax.saxutils import escape

LINE = '#4a6fa5'; GRID = '#c9d4e6'; TEXT = '#2f3d5c'; FILL = '#eef3fb'
FONT = "font-family=\"'Hiragino Sans','Noto Sans JP','Noto Sans CJK JP',sans-serif\""


def _svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
            '<rect width="%d" height="%d" fill="#fff"/>%s</svg>' % (w, h, w, h, w, h, body))


def _t(x, y, s, size=30, anchor='middle', color=TEXT, weight='normal'):
    return '<text x="%.1f" y="%.1f" font-size="%d" text-anchor="%s" fill="%s" font-weight="%s" %s>%s</text>' % (
        x, y, size, anchor, color, weight, FONT, escape(str(s)))


def _l(x1, y1, x2, y2, color=LINE, wd=3, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ''
    return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"%s stroke-linecap="round"/>' % (
        x1, y1, x2, y2, color, wd, d)


def line_graph(labels, values=None, ymax=10, ystep=1, ylabel_every=None, yunit='', xunit='', title='',
               blank=False, w=1000, h=620, wave=False, ymin=0):
    """折れ線グラフ. labels: x-axis labels (e.g. ['9','10','11'] with xunit='時').
    values: numbers (None = no point). blank=True draws only the axes and grid, for the child to plot.
    ylabel_every: write a number every n steps (default: every step if few, else every 2 or 5).
    wave=True draws the ≈ mark that shows the axis is cut between 0 and ymin (波線、省略)."""
    L, R, T, B = 110, 40, 70 if title else 40, 90
    pw, ph = w - L - R, h - T - B
    n = len(labels); steps = int(round((ymax - ymin) / ystep))
    ev = ylabel_every or (1 if steps <= 12 else 2 if steps <= 24 else 5)
    gx = lambda i: L + pw * (i + 0.5) / n
    gy = lambda v: T + ph - ph * (v - ymin) / (ymax - ymin)
    b = []
    if title: b.append(_t(w / 2, 45, title, 32, weight='bold'))
    for k in range(steps + 1):
        y = T + ph - ph * k / steps
        b.append(_l(L, y, L + pw, y, GRID, 1.5))
        if k % ev == 0:
            v = ymin + k * ystep; b.append(_t(L - 14, y + 10, ('%g' % v), 28, 'end'))
    for i in range(n):
        b.append(_l(gx(i), T, gx(i), T + ph, GRID, 1.5))
        b.append(_t(gx(i), T + ph + 40, labels[i], 28))
    b.append(_l(L, T - 10, L, T + ph, LINE, 3)); b.append(_l(L, T + ph, L + pw + 10, T + ph, LINE, 3))
    if yunit: b.append(_t(L - 14, T - 16, '（%s）' % yunit, 26, 'end'))
    if xunit: b.append(_t(L + pw, T + ph + 78, '（%s）' % xunit, 26, 'end'))
    if wave:
        y0 = T + ph - 12
        b.append('<path d="M%d %d l12 -8 l12 16 l12 -8" fill="none" stroke="%s" stroke-width="3"/>' % (L - 18, y0, LINE))
    if values and not blank:
        pts = [(gx(i), gy(v)) for i, v in enumerate(values) if v is not None]
        b.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="4" stroke-linejoin="round"/>' % (
            ' '.join('%.1f,%.1f' % p for p in pts), LINE))
        b += ['<circle cx="%.1f" cy="%.1f" r="7" fill="%s"/>' % (x, y, LINE) for x, y in pts]
    return _svg(w, h, ''.join(b))


def cuboid(a, b, c, unit='cm', labels=True, w=1000, h=560, names=None, hidden=True):
    """直方体の見取り図: a = 横, b = おく行き, c = 高さ (numbers, drawn to scale; the cube when a==b==c).
    labels=True writes the lengths; give a list of 3 strings to write something else (e.g. ['5cm','□cm','3cm']).
    names: dict of vertex letters, keys 'A'…'H' → shown at the corners (A,B,C,D = front face from top-left clockwise,
    E,F,G,H = back face in the same order). hidden=True draws the hidden edges dashed."""
    s = min((w - 260) / (a + b * 0.5), (h - 160) / (c + b * 0.5))
    dx, dy = b * 0.5 * s * 0.85, -b * 0.5 * s * 0.6
    x0 = (w - (a * s + dx)) / 2; y0 = (h + c * s + (-dy)) / 2 - 10
    F = [(x0, y0 - c * s), (x0 + a * s, y0 - c * s), (x0 + a * s, y0), (x0, y0)]      # front: TL TR BR BL
    K = [(x + dx, y + dy) for x, y in F]                                                # back
    e = []
    e.append('<polygon points="%s" fill="%s" stroke="none"/>' % (' '.join('%.1f,%.1f' % p for p in F), FILL))
    for i in range(4): e.append(_l(*F[i], *F[(i + 1) % 4]))
    for i, j in ((0, 1), (1, 2)): e.append(_l(*K[i], *K[j]))
    for i in (0, 1, 2): e.append(_l(*F[i], *K[i]))
    if hidden:
        e.append(_l(*K[2], *K[3], dash='12 10')); e.append(_l(*K[3], *K[0], dash='12 10')); e.append(_l(*F[3], *K[3], dash='12 10'))
    else:
        e.append(_l(*K[3], *K[0])); e.append(_l(*K[2], *K[3])); e.append(_l(*F[3], *K[3]))
    if labels:
        lab = labels if isinstance(labels, (list, tuple)) else ['%g%s' % (a, unit), '%g%s' % (b, unit), '%g%s' % (c, unit)]
        e.append(_t((F[3][0] + F[2][0]) / 2, F[3][1] + 44, lab[0]))
        e.append(_t((F[2][0] + K[2][0]) / 2 + 22, (F[2][1] + K[2][1]) / 2 + 30, lab[1], anchor='start'))
        e.append(_t(F[3][0] - 16, (F[0][1] + F[3][1]) / 2 + 10, lab[2], anchor='end'))
    if names:
        pos = dict(zip('ABCD', F)); pos.update(zip('EFGH', K))
        off = {'A': (-22, -10), 'B': (8, -14), 'C': (14, 26), 'D': (-26, 26), 'E': (-26, -12), 'F': (12, -12), 'G': (16, 10), 'H': (-26, 10)}
        for k, v in names.items():
            x, y = pos[k]; ox, oy = off[k]; e.append(_t(x + ox, y + oy, v, 30, weight='bold'))
    return _svg(w, h, ''.join(e))


def cube_net(faces=None, cell=150, w=1000, h=None, layout='cross'):
    """立方体の展開図. layout 'cross' (十字形) or 't' (階段形). faces: list of 6 labels written in the squares (optional).
    Squares are listed left-to-right, top-to-bottom."""
    shapes = {'cross': [(1, 0), (0, 1), (1, 1), (2, 1), (3, 1), (1, 2)],
              't': [(0, 0), (0, 1), (1, 1), (2, 1), (2, 2), (3, 2)]}
    cells = shapes[layout]; cols = max(x for x, _ in cells) + 1; rows = max(y for _, y in cells) + 1
    h = h or rows * cell + 60
    ox = (w - cols * cell) / 2; oy = (h - rows * cell) / 2
    e = []
    for i, (cx, cy) in enumerate(cells):
        x, y = ox + cx * cell, oy + cy * cell
        e.append('<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="%s" stroke="%s" stroke-width="3"/>' % (x, y, cell, cell, FILL, LINE))
        if faces and i < len(faces) and faces[i]: e.append(_t(x + cell / 2, y + cell / 2 + 14, faces[i], 40, weight='bold'))
    return _svg(w, h, ''.join(e))


def grid(cols=10, rows=6, cell=None, w=1000, h=None, dots=False):
    """方眼（ます目）. For drawing shapes such as 垂直・平行, 四角形. dots=True gives a dot grid."""
    cell = cell or int((w - 40) / cols); h = h or rows * cell + 40
    ox = (w - cols * cell) / 2; oy = (h - rows * cell) / 2; e = []
    if dots:
        e += ['<circle cx="%.1f" cy="%.1f" r="4" fill="%s"/>' % (ox + i * cell, oy + j * cell, LINE) for i in range(cols + 1) for j in range(rows + 1)]
    else:
        e += [_l(ox + i * cell, oy, ox + i * cell, oy + rows * cell, GRID, 2) for i in range(cols + 1)]
        e += [_l(ox, oy + j * cell, ox + cols * cell, oy + j * cell, GRID, 2) for j in range(rows + 1)]
    return _svg(w, h, ''.join(e))


def lines(segs, w=1000, h=500, labels=()):
    """Free drawing: segs = [(x1,y1,x2,y2[,'dash'])…] in a w×h box; labels = [(x,y,'ア')…]. For 垂直・平行 or angle figures."""
    e = [_l(s[0], s[1], s[2], s[3], dash='12 10' if len(s) > 4 and s[4] == 'dash' else None) for s in segs]
    e += [_t(x, y, s, 32, weight='bold') for x, y, s in labels]
    return _svg(w, h, ''.join(e))


def png(svg, path, scale=1.0):
    """Save an SVG as PNG (for checking how a figure looks). Needs: pip install cairosvg"""
    import cairosvg
    cairosvg.svg2png(bytestring=svg.encode('utf8'), write_to=path, scale=scale)
