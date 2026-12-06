"""Turn Twemoji SVGs into printable flat-colour outlines for the nameplate maker.

For every emoji (no skin-tone variants): rasterise, snap pixels to the SVG's own fill
colours, merge near-identical shades, clean specks that cannot print, and trace each
colour into polygons (with holes). Output: one JSON file per emoji group + an index.
usage: python3 build_emoji.py <twemoji svg dir> <emojibase en data.json> <cldr ar> <cldr ar derived> <out dir>
"""
import sys, os, re, json, io
import numpy as np, cv2, cairosvg

SVG, EB, AR1, AR2, OUT = sys.argv[1:6]
N = 128                 # raster size of the 36x36 twemoji box
os.makedirs(OUT, exist_ok=True)

def srgb_to_lab(rgb):
    c = np.asarray(rgb, float) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

def hexes(svg_text):
    out = []
    for h in re.findall(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b', svg_text):
        if len(h) == 3: h = ''.join(ch * 2 for ch in h)
        h = h.lower()
        if h not in out: out.append(h)
    return out

def process(svg_text):
    png = cairosvg.svg2png(bytestring=svg_text.encode(), output_width=N, output_height=N)
    img = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_UNCHANGED)
    if img is None or img.shape[2] < 4: return None
    rgb = img[..., 2::-1].astype(float); alpha = img[..., 3]
    solid = alpha >= 128
    if solid.sum() < 20: return None
    pal = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in hexes(svg_text)]
    if not pal: pal = [tuple(np.median(rgb[solid], 0).astype(int))]
    pal = np.array(pal, float)
    lab_pix = srgb_to_lab(rgb[solid]); lab_pal = srgb_to_lab(pal)
    lab_lab = np.argmin(((lab_pix[:, None, :] - lab_pal[None]) ** 2).sum(-1), 1)
    label = np.full(alpha.shape, -1, int); label[solid] = lab_lab
    # merge near-identical shades (delta E < 10), biggest area wins
    used = sorted(set(lab_lab.tolist()), key=lambda k: -(lab_lab == k).sum())
    groups = []
    for k in used:
        for g in groups:
            if np.linalg.norm(lab_pal[k] - lab_pal[g[0]]) < 10: g.append(k); break
        else: groups.append([k])
    remap = {k: gi for gi, g in enumerate(groups) for k in g}
    lab2 = np.full(alpha.shape, -1, int)
    for k, gi in remap.items(): lab2[label == k] = gi
    colors = [pal[g[0]] for g in groups]
    # clean specks: components smaller than ~9 px go to the most common neighbour label
    for it in range(2):
        for gi in range(len(colors)):
            m = (lab2 == gi).astype(np.uint8)
            n, cc, stats, _ = cv2.connectedComponentsWithStats(m, connectivity=4)
            for c in range(1, n):
                if stats[c, cv2.CC_STAT_AREA] < 9:
                    blob = cc == c
                    ring = cv2.dilate(blob.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~blob
                    nb = lab2[ring]; nb = nb[nb != gi]
                    lab2[blob] = np.bincount(nb + 1).argmax() - 1 if nb.size else -1
    # trace each colour at 2x with a half-pixel overlap so neighbouring colours meet without gaps
    ys, xs = np.where(lab2 >= 0)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    out_cols, out_polys, out_area = [], [], []
    for gi, col in enumerate(colors):
        m = (lab2 == gi)
        area = int(m.sum())
        if area < 9: continue
        m2 = cv2.resize(m.astype(np.uint8), (N * 2, N * 2), interpolation=cv2.INTER_NEAREST)
        m2 = cv2.dilate(m2, np.ones((2, 2), np.uint8))
        cnts, hier = cv2.findContours(m2, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
        if hier is None: continue
        hier = hier[0]; polys = []
        for i, c in enumerate(cnts):
            if hier[i][3] != -1: continue                       # outer rings only here
            if cv2.contourArea(c) < 6: continue
            rings = [c]
            ch = hier[i][2]
            while ch != -1:
                if cv2.contourArea(cnts[ch]) >= 6: rings.append(cnts[ch])
                ch = hier[ch][0]
            poly = []
            for r in rings:
                a = cv2.approxPolyDP(r, 1.2, True).reshape(-1, 2)
                if len(a) < 3: continue
                a = a - np.array([x0 * 2, y0 * 2])
                poly.append(a.reshape(-1).tolist())
            if poly: polys.append(poly)
        if polys:
            out_cols.append('%02x%02x%02x' % tuple(int(v) for v in col)); out_polys.append(polys); out_area.append(area)
    if not out_cols: return None
    return {"w": int((x1 - x0) * 2), "h": int((y1 - y0) * 2), "c": out_cols, "a": out_area, "p": out_polys}

eb = json.load(open(EB))
ar1 = json.load(open(AR1))['annotations']['annotations']
ar2 = json.load(open(AR2))['annotationsDerived']['annotations']
GROUPS = {0: 'smileys', 1: 'people', 3: 'animals', 4: 'food', 5: 'travel', 6: 'activities', 7: 'objects', 8: 'symbols', 9: 'flags'}
files = {g: [] for g in GROUPS.values()}
missing = 0
for e in sorted(eb, key=lambda e: e.get('order', 1e9)):
    g = GROUPS.get(e.get('group'))
    if g is None: continue
    hx = e['hexcode'].lower()
    cands = [hx, hx.replace('-fe0f', ''), re.sub(r'^([0-9a-f]+)-fe0f', r'\1', hx)]
    path = next((os.path.join(SVG, c + '.svg') for c in cands if os.path.exists(os.path.join(SVG, c + '.svg'))), None)
    if not path: missing += 1; continue
    d = process(open(path).read())
    if not d: missing += 1; continue
    u = e['emoji']; a = ar1.get(u) or ar2.get(u) or ar1.get(u.replace('️', '')) or ar2.get(u.replace('️', '')) or {}
    d.update({"u": u, "n": e.get('label', ''), "ar": (a.get('tts') or [''])[0],
              "k": ' '.join((a.get('default') or [])[:6] + (e.get('tags') or [])[:4])})
    files[g].append(d)
index = {}
for g, items in files.items():
    s = json.dumps(items, separators=(',', ':'), ensure_ascii=False)
    open(os.path.join(OUT, f'emoji_{g}.json'), 'w', encoding='utf-8').write(s)
    index[g] = {"count": len(items), "kb": len(s.encode()) // 1024}
print(json.dumps(index), "missing", missing)
