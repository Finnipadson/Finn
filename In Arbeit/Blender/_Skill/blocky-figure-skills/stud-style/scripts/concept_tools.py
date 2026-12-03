"""concept_tools.py - make blocky builds match the concept sheet (measured, not eyeballed).

Pipeline (all numpy + bpy, runs headless):
  sheet = analyze_sheet(path, out_dir)          # finds FRONT/SIDE/BACK/3-4 in the top row, masks, ground line, debug png
  hull  = visual_hull(sheet, height_bu, cell)   # carves a voxel mass from the front + side (+ back) silhouettes
  roles = color_voxels(hull, sheet, palette)    # every surface voxel gets the concept colour, snapped to the palette
  hull_to_parts(hull, roles, mats, parts, group_fn)   # builds the voxels as (slightly tilted) blocks into kit Parts
  score = score_views(NAME, sheet, out_png)     # orthographic silhouettes vs concept -> IoU % per view + diff image

Image conventions (the concept template guarantees them):
  FRONT  image-left = character's RIGHT = -X        (model faces -Y)
  SIDE   shows the character's LEFT side, facing image-left: image-left = front = -Y
  BACK   true rear view: image-left = character's LEFT = +X  (mirrored front)
Reconstructed re-implementation; tested with Blender 5.3.
"""
import bpy, os, math, random
import numpy as np
from mathutils import Vector

VIEW_ORDER = ("front", "side", "back", "threeq")

# ----------------------------------------------------------------------------- image io
def load_rgb(path):
    """-> float32 HxWx3 in sRGB 0..1, row 0 = top of the image."""
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1, :, :3].copy()

def save_rgb(path, rgb):
    h, w = rgb.shape[:2]
    a = np.ones((h, w, 4), np.float32); a[..., :3] = np.clip(rgb, 0, 1)
    img = bpy.data.images.new(os.path.basename(path), w, h)
    img.pixels.foreach_set(a[::-1].ravel()); img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)

def hex2rgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# ----------------------------------------------------------------------------- masks
def _dilate(m):
    p = np.pad(m, 1)
    return p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]

def fill_holes(mask):
    """Foreground = everything the background flood from the border cannot reach."""
    bg = ~mask
    reach = np.zeros_like(mask); reach[0, :] = bg[0, :]; reach[-1, :] = bg[-1, :]; reach[:, 0] = bg[:, 0]; reach[:, -1] = bg[:, -1]
    for _ in range(4 * max(mask.shape)):
        nxt = _dilate(reach) & bg
        if (nxt == reach).all(): break
        reach = nxt
    return ~reach

def fg_mask(rgb, bg=None, tol=0.11):
    if bg is None:
        border = np.concatenate([rgb[5], rgb[-6], rgb[:, 5], rgb[:, -6]])             # 5 px inside: some sheets have a dark frame line
        bg = np.median(border, axis=0)
    return np.linalg.norm(rgb - bg, axis=2) > tol, bg

def _bbox(m):
    ys, xs = np.nonzero(m)
    return (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(xs) else (0, 0, m.shape[1], m.shape[0])

def find_views(rgb, fg, n=4):
    """Top row of the sheet -> list of boxes (x0, y0, x1, y1), left to right. n = number of views in the top row
    (rim pieces split by the dark marker blocks on the rim are merged at their smallest gaps until n remain)."""
    H, W = fg.shape; occ = fg.mean(1)
    start = int(np.argmax(occ > 0.002)); end = int(0.58 * H)
    for r in range(int(0.35 * H), int(0.75 * H)):
        if occ[r] < 0.002: end = r; break
    # 1) preferred: one gold pedestal rim per view -> split halfway between neighbouring rims
    gold = np.linalg.norm(rgb[start:end] - hex2rgb("#FFC21A"), axis=2) < 0.28
    gcol = gold.sum(0) > 2
    gsegs, inside, s0, gap = [], False, 0, 0
    for x in range(W):
        if gcol[x]:
            if not inside: inside, s0 = True, x
            gap = 0
        elif inside:
            gap += 1
            if gap > 0.02 * W: gsegs.append((s0, x - gap + 1)); inside = False
    if inside: gsegs.append((s0, W))
    gsegs = [s for s in gsegs if s[1] - s[0] > 0.03 * W]
    while n and len(gsegs) > n:                                         # merge the closest neighbours
        i = min(range(len(gsegs) - 1), key=lambda k: gsegs[k + 1][0] - gsegs[k][1])
        gsegs[i:i + 2] = [(gsegs[i][0], gsegs[i + 1][1])]
    if len(gsegs) >= 3:
        cuts = [0] + [(gsegs[i][1] + gsegs[i + 1][0]) // 2 for i in range(len(gsegs) - 1)] + [W]
        return [((cuts[i], start, cuts[i + 1], end), (gsegs[i][0] - cuts[i], gsegs[i][1] - cuts[i])) for i in range(len(gsegs))]
    # 2) fallback: background gaps between the views
    col = fg[start:end].mean(0) > 0.004
    segs, inside, s0, gap = [], False, 0, 0
    for x in range(W):
        if col[x]:
            if not inside: inside, s0 = True, x
            gap = 0
        elif inside:
            gap += 1
            if gap > 0.012 * W: segs.append((s0, x - gap + 1)); inside = False
    if inside: segs.append((s0, W))
    segs = [s for s in segs if s[1] - s[0] > 0.08 * W]
    return [((a, start, b, end), (0, b - a)) for a, b in segs]

def components(mask):
    """Connected components (4-neighbour) -> list of index arrays (ys, xs), largest first."""
    from collections import deque
    lab = np.zeros(mask.shape, np.int32); comps = []; h, w = mask.shape
    for y0, x0 in zip(*np.nonzero(mask)):
        if lab[y0, x0]: continue
        n = len(comps) + 1; q = deque([(y0, x0)]); lab[y0, x0] = n; ys, xs = [], []
        while q:
            y, x = q.popleft(); ys.append(y); xs.append(x)
            for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= yy < h and 0 <= xx < w and mask[yy, xx] and not lab[yy, xx]:
                    lab[yy, xx] = n; q.append((yy, xx))
        comps.append((np.array(ys), np.array(xs)))
    return sorted(comps, key=lambda c: -len(c[0]))

def keep_own(mask, span, ground=None):
    """Keep only this view's figure: the largest component always; drop pieces of neighbouring views (touching
    the left/right crop edge), drop small props standing on the ground line (< 15 % of the largest), keep the
    rest if it overlaps the own pedestal span (x0, x1) or is big."""
    core = mask.copy()
    for _ in range(5): core = ~_dilate(~core)                          # erode: cut thin glow-halo bridges
    comps = components(core); out = np.zeros_like(mask)
    if not comps: return out
    big = len(comps[0][0]); w = mask.shape[1]
    for n, (ys, xs) in enumerate(comps):
        if n == 0: out[ys, xs] = True; continue
        if xs.min() == 0 or xs.max() == w - 1: continue
        if ground is not None and ys.max() >= ground - 8 and len(ys) < 0.15 * big: continue
        m = 0.1 * (span[1] - span[0])                               # must reach clearly into the own pedestal span
        if (xs.max() >= span[0] + m and xs.min() <= span[1] - m) or len(ys) > 0.25 * big:
            out[ys, xs] = True
    for _ in range(7): out = _dilate(out)                              # grow back, but only inside the original mask
    return out & mask

def ground_row(mask, rgb, gold="#FFC21A"):
    """Row index (in the crop) where the figure meets the pedestal: scan up from the gold rim while the
    silhouette is as wide as the pedestal floor. Floating figures: the gap row above the floor."""
    g = np.linalg.norm(rgb - hex2rgb(gold), axis=2) < 0.28
    rows = np.nonzero(g.sum(1) > 0.02 * mask.shape[1])[0]
    if not len(rows): return mask.shape[0]
    rim = rows.min(); width = mask.sum(1); rim_w = width[rim:].max()
    r = rim; floor_top = max(0, rim - int(0.12 * rim_w))       # the visible floor disc is flat: wide-legged figures
    while r > floor_top and width[r - 1] >= 0.55 * rim_w: r -= 1   # (crabs, scorpions) must not count as floor
    while r > 0 and width[r - 1] == 0: r -= 1          # floating figure: skip the empty gap
    return r if width[:r].sum() > 0 else rim

def analyze_sheet(path, out_dir, names=VIEW_ORDER, boxes=None, tol=0.11, grounds=None):
    """Find the views, mask the figure (pedestal + labels removed), save a debug png. Returns a dict per view:
    rgb crop, mask (figure only, holes filled), ground (row in crop), box. Check the debug png before building!
    boxes / grounds: manual overrides {view: (x0,y0,x1,y1)} / {view: row} when the automatic split is wrong."""
    rgb = load_rgb(path); fg, bg = fg_mask(rgb, tol=tol)
    found = {v: (b, (0, b[2] - b[0])) for v, b in boxes.items()} if boxes else dict(zip(names, find_views(rgb, fg)))
    sheet, dbg = {"path": path, "bg": bg}, []
    for v, ((x0, y0, x1, y1), span) in found.items():
        crop = rgb[y0:y1, x0:x1]; m = fill_holes(fg[y0:y1, x0:x1])
        gr = (grounds or {}).get(v) or ground_row(m, crop)
        fig = m.copy(); fig[gr:] = False
        fig = keep_own(fig, span, gr)
        sheet[v] = {"rgb": crop, "mask": fig, "ground": gr, "box": (x0, y0, x1, y1)}
        d = crop.copy(); d[fig] = d[fig] * 0.5 + np.array([0.0, 0.6, 0.0]) * 0.5
        d[max(gr - 1, 0):gr + 1] = (1, 0, 0); dbg.append(d)
    if dbg:
        h = max(d.shape[0] for d in dbg)
        dbg = [np.pad(d, ((0, h - d.shape[0]), (0, 6), (0, 0)), constant_values=1) for d in dbg]
        os.makedirs(out_dir, exist_ok=True); save_rgb(os.path.join(out_dir, "concept_views_debug.png"), np.concatenate(dbg, axis=1))
    return sheet

# ----------------------------------------------------------------------------- visual hull
def _cell_cover(mask, n_rows, n_cols):
    """Fraction of mask pixels per cell when the (bbox-cropped) mask is split into n_rows x n_cols cells."""
    h, w = mask.shape
    ri = np.minimum((np.arange(h) * n_rows) // h, n_rows - 1); ci = np.minimum((np.arange(w) * n_cols) // w, n_cols - 1)
    acc = np.zeros((n_rows, n_cols)); cnt = np.zeros((n_rows, n_cols))
    np.add.at(acc, (ri[:, None].repeat(w, 1), ci[None, :].repeat(h, 0)), mask.astype(float))
    np.add.at(cnt, (ri[:, None].repeat(w, 1), ci[None, :].repeat(h, 0)), 1.0)
    return acc / np.maximum(cnt, 1)

def visual_hull(sheet, height_bu, cell=0.08, cover=0.4, use_back=True, rounded=True):
    """Carve voxels: occ[x,y,z] = front(z,x) AND side(z,y) [AND mirrored back(z,x)].
    height_bu = figure height (top of figure to its lowest point). Returns dict with occ, origin, cell, z_float."""
    f, s = sheet["front"], sheet["side"]
    fx0, fy0, fx1, fy1 = _bbox(f["mask"]); sx0, sy0, sx1, sy1 = _bbox(s["mask"])
    fm = f["mask"][fy0:fy1, fx0:fx1]; sm = s["mask"][sy0:sy1, sx0:sx1]
    kf = height_bu / fm.shape[0]; ks = height_bu / sm.shape[0]
    nz = max(1, round(height_bu / cell)); nx = max(1, round(fm.shape[1] * kf / cell)); ny = max(1, round(sm.shape[1] * ks / cell))
    F = _cell_cover(fm, nz, nx) >= cover; S = _cell_cover(sm, nz, ny) >= cover
    if use_back and "back" in sheet:
        b = sheet["back"]; bx0, by0, bx1, by1 = _bbox(b["mask"])
        bm = b["mask"][by0:by1, bx0:bx1][:, ::-1]                       # mirror: back image-left = +X
        F &= _cell_cover(bm, nz, nx) >= cover * 0.75
    Fz, Sz = F[::-1], S[::-1]                                           # row 0 = top -> z index 0 = bottom
    if rounded:
        occ = np.zeros((nx, ny, nz), bool)
        xi = np.arange(nx) + 0.5; yi = np.arange(ny) + 0.5
        for k in range(nz):
            for xa, xb in _runs(Fz[k]):
                for ya, yb in _runs(Sz[k]):
                    cx, cy = (xa + xb) / 2, (ya + yb) / 2; rx, ry = max((xb - xa) / 2, 0.5), max((yb - ya) / 2, 0.5)
                    occ[:, :, k] |= (((xi[:, None] - cx) / rx) ** 2 + ((yi[None, :] - cy) / ry) ** 2) <= 1.0
        occ &= Fz.T[:, None, :] & Sz.T[None, :, :]
    else:
        occ = Fz.T[:, None, :] & Sz.T[None, :, :]                       # (nx, ny, nz) - boxy cross-sections
    z_float = (f["ground"] - fy1) * kf                                  # gap between ground line and figure bottom
    origin = Vector((-nx * cell / 2, -ny * cell / 2, max(z_float, 0.0)))
    return {"occ": occ, "origin": origin, "cell": cell, "k_front": kf, "k_side": ks,
            "front_bbox": (fx0, fy0, fx1, fy1), "side_bbox": (sx0, sy0, sx1, sy1), "z_float": z_float}

def _runs(row):
    """Index runs [a, b) of True values in a 1-D bool array."""
    runs, a = [], None
    for i, v in enumerate(row):
        if v and a is None: a = i
        elif not v and a is not None: runs.append((a, i)); a = None
    if a is not None: runs.append((a, len(row)))
    return runs

def surface(occ):
    p = np.pad(occ, 1)
    nb = [p[2:, 1:-1, 1:-1], p[:-2, 1:-1, 1:-1], p[1:-1, 2:, 1:-1], p[1:-1, :-2, 1:-1], p[1:-1, 1:-1, 2:], p[1:-1, 1:-1, :-2]]
    exp = np.stack([~n for n in nb], axis=-1)                           # +x,-x,+y,-y,+z,-z exposed
    return occ & exp.any(-1), exp

def color_voxels(hull, sheet, palette, strict=("white", "glow"), strict_dist=0.16, smooth=2):
    """palette {role: '#hex'} -> roles array (same shape as occ, '' = interior). Colour from the view that sees the
    voxel's most exposed side (+-X: side view, -Y: front, +Y: back, top/bottom: side), averaged over the voxel's
    pixel area, snapped to the nearest palette colour. Roles in `strict` (small bright accents) only win when the
    colour is really close (strict_dist), so highlights and outlines don't turn into noise. `smooth` passes of a
    majority filter over the surface remove single-voxel speckles."""
    occ, cell = hull["occ"], hull["cell"]; nx, ny, nz = occ.shape
    surf, exp = surface(occ)
    roles_l = list(palette); cols = np.stack([hex2rgb(palette[r]) for r in roles_l])
    def sample(view, u, v, du, dv):            # mean colour of the voxel's footprint in the view
        d = sheet[view]; x0, y0, x1, y1 = _bbox(d["mask"]); rgb = d["rgb"]; acc = 0
        for fu in (-0.3, 0.0, 0.3):
            for fv in (-0.3, 0.0, 0.3):
                px = np.clip((x0 + (u + fu * du) * (x1 - x0)).astype(int), 0, rgb.shape[1] - 1)
                py = np.clip((y0 + (v + fv * dv) * (y1 - y0)).astype(int), 0, rgb.shape[0] - 1)
                acc = acc + rgb[py, px]
        return acc / 9
    X, Y, Z = np.nonzero(surf)
    ux, uy, vz = (X + 0.5) / nx, (Y + 0.5) / ny, 1 - (Z + 0.5) / nz
    e = exp[X, Y, Z]
    use_front = e[:, 3] & ~e[:, 0] & ~e[:, 1]
    use_back = e[:, 2] & ~e[:, 0] & ~e[:, 1] & ~use_front
    rgb = sample("side", uy, vz, 1 / ny, 1 / nz)
    if use_front.any(): rgb[use_front] = sample("front", ux[use_front], vz[use_front], 1 / nx, 1 / nz)
    if use_back.any() and "back" in sheet: rgb[use_back] = sample("back", 1 - ux[use_back], vz[use_back], 1 / nx, 1 / nz)
    dist = np.linalg.norm(rgb[:, None, :] - cols[None, :, :], axis=2)
    for i, r in enumerate(roles_l):
        if r in strict: dist[:, i] = np.where(dist[:, i] < strict_dist, dist[:, i] * 0.5, 9.0)
    idx = dist.argmin(1)
    lab = np.full(occ.shape, -1, np.int16); lab[X, Y, Z] = idx
    for _ in range(smooth):                     # majority filter over the 26-neighbourhood (surface voxels only)
        cnt = np.zeros(occ.shape + (len(roles_l),), np.int16)
        p = np.pad(lab, 1, constant_values=-1)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    sh = p[1 + dx:1 + dx + nx, 1 + dy:1 + dy + ny, 1 + dz:1 + dz + nz]
                    for r in range(len(roles_l)): cnt[..., r] += (sh == r)
        best = cnt.argmax(-1); own = np.take_along_axis(cnt, np.clip(lab, 0, None)[..., None].astype(np.int64), -1)[..., 0]
        change = surf & (cnt.max(-1) >= 2 * own) & (own <= 2)
        lab = np.where(change, best, lab)
    roles = np.full(occ.shape, "", dtype=object)
    roles[X, Y, Z] = [roles_l[i] for i in lab[X, Y, Z]]
    return roles

def voxel_center(hull, i, j, k):
    c = hull["cell"]; o = hull["origin"]
    return Vector((o.x + (i + 0.5) * c, o.y + (j + 0.5) * c, o.z + (k + 0.5) * c))

def hull_to_parts(hull, roles, mats, parts, group_fn, z_base=0.0, tilt=4.0, jitter=0.1, seed=1, size=1.08):
    """Build every surface voxel as a slightly tilted, slightly oversized block (no cracks, 'many small tilted
    blocks' look) into the Part returned by group_fn(center) (a key of `parts`). mats: {role: material}."""
    rnd = random.Random(seed); c = hull["cell"]; n = 0
    X, Y, Z = np.nonzero(roles != "")
    for i, j, k in zip(X, Y, Z):
        p = voxel_center(hull, i, j, k) + Vector((0, 0, z_base))
        s = c * size * (1 + rnd.uniform(-jitter, jitter))
        parts[group_fn(p)].box((s, s, s), p, mats[roles[i, j, k]], [rnd.uniform(-tilt, tilt) for _ in range(3)])
        n += 1
    return n

# ----------------------------------------------------------------------------- scoring
def _render_mask(objs, axis, res=256):
    """Orthographic silhouette of objs along axis: 'front' (-Y side), 'side' (+X side), 'back' (+Y side)."""
    sc = bpy.context.scene; bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    ctr = (lo + hi) / 2; ext = (hi - lo).length
    cd = bpy.data.cameras.new("CT_Cam"); cd.type = 'ORTHO'; cd.ortho_scale = ext * 1.05
    cam = bpy.data.objects.new("CT_Cam", cd); sc.collection.objects.link(cam)
    d = {"front": Vector((0, -1, 0)), "side": Vector((1, 0, 0)), "back": Vector((0, 1, 0))}[axis]
    cam.location = ctr + d * ext * 2; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    old = (sc.camera, sc.render.engine, sc.render.film_transparent, sc.render.resolution_x, sc.render.resolution_y,
           sc.render.resolution_percentage, sc.render.filepath, sc.render.image_settings.color_mode)
    hidden = [o for o in sc.objects if o.type in ('MESH', 'CURVE') and o not in objs and not o.hide_render]
    for o in hidden: o.hide_render = True
    sc.camera = cam
    try: sc.render.engine = 'BLENDER_WORKBENCH'
    except TypeError: pass
    sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    tmp = os.path.join(bpy.app.tempdir or os.environ.get("TEMP", "."), f"ct_{axis}.png"); sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(tmp, check_existing=False); w, h = img.size
    a = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(a); bpy.data.images.remove(img)
    a = a.reshape(h, w, 4)[::-1]
    for o in hidden: o.hide_render = False
    (sc.camera, sc.render.engine, sc.render.film_transparent, sc.render.resolution_x, sc.render.resolution_y,
     sc.render.resolution_percentage, sc.render.filepath, sc.render.image_settings.color_mode) = old
    bpy.data.objects.remove(cam); bpy.data.cameras.remove(cd)
    return a[..., 3] > 0.5, a[..., :3]

def _norm(mask, H=160, W=None):
    x0, y0, x1, y1 = _bbox(mask); m = mask[y0:y1, x0:x1]
    W = W or max(1, round(H * m.shape[1] / max(m.shape[0], 1)))
    ri = (np.arange(H) * m.shape[0]) // H; ci = (np.arange(W) * m.shape[1]) // W
    return m[ri][:, ci]

def _resize(m, H, W):
    ri = (np.arange(H) * m.shape[0]) // H; ci = (np.arange(W) * m.shape[1]) // W
    return m[ri][:, ci]

def _register(a, mm):
    """Best overlay of the model mask on the (bbox-cropped, resized) concept mask a: model cropped to its bbox,
    scaled by s (relative to a's height), centred on a's centroid, shifted +-6 %. Returns (iou, b, s, shift)."""
    H, W = a.shape; x0, y0, x1, y1 = _bbox(mm); m = mm[y0:y1, x0:x1]
    ca = np.argwhere(a).mean(0); best = (-1, None, 1.0, (0, 0))
    for sc in np.linspace(0.8, 1.2, 9):
        h = max(1, round(H * sc)); w = max(1, round(h * m.shape[1] / m.shape[0])); r = _resize(m, h, w)
        cm = np.argwhere(r).mean(0)
        for dy in np.linspace(-0.06, 0.06, 5) * H:
            for dx in np.linspace(-0.06, 0.06, 5) * W:
                oy = int(round(ca[0] - cm[0] + dy)); ox = int(round(ca[1] - cm[1] + dx))
                b = np.zeros_like(a)
                ys, xs = max(oy, 0), max(ox, 0); ye, xe = min(oy + h, H), min(ox + w, W)
                if ye <= ys or xe <= xs: continue
                b[ys:ye, xs:xe] = r[ys - oy:ye - oy, xs - ox:xe - ox]
                lost = r.sum() - b.sum()
                iou = (a & b).sum() / max((a | b).sum() + lost, 1)
                if iou > best[0]: best = (iou, b, sc, (dx / W, dy / H))
    return best

def open_gaps(sheet, views=("front", "side", "back"), light=0.72, grey=0.07, sat=0.25):
    """analyze_sheet fills every hole; on a light grey sheet that also fills the daylight between legs / under claws / inside an
    antenna arc, and cuts thin tips. Take the background-grey pixels out again and add the thin saturated ones -> honest IoU."""
    for v in views:
        if v not in sheet: continue
        c = sheet[v]["rgb"][..., :3]; m = sheet[v]["mask"]; hi, lo = c.max(-1), c.min(-1); gr = sheet[v]["ground"]
        m2 = (m & ~((lo > light) & (hi - lo < grey))) | (hi - lo > sat); m2[int(gr) + 1:] = False; sheet[v]["mask"] = m2
    return sheet

def score_views(name, sheet, out_png, views=("front", "side", "back"), exclude=("_Pedestal", "_Props")):
    """Silhouette match of the built figure vs the concept, per view. The model silhouette is overlaid on the
    concept (centroid-aligned, best scale 0.8-1.2 and shift searched) -> IoU (shape) + aspect error (proportion). Diff image: grey = both,
    RED = in concept but missing on the model, BLUE = model has extra. Returns {view: {iou, aspect}}."""
    coll = bpy.data.collections[f"BK_{name}"]
    objs = [o for o in coll.all_objects if o.type == 'MESH' and not any(e in o.name for e in exclude)]
    rows, res = [], {}
    for v in views:
        if v not in sheet: continue
        cm = sheet[v]["mask"]; mm, mrgb = _render_mask(objs, v)
        cx0, cy0, cx1, cy1 = _bbox(cm); H = 160; W = max(1, round(H * (cx1 - cx0) / (cy1 - cy0)))
        a = _norm(cm, H, W)
        iou, b, size, shift = _register(a, mm)
        mx0, my0, mx1, my1 = _bbox(mm)
        aspect = ((mx1 - mx0) / (my1 - my0)) / ((cx1 - cx0) / (cy1 - cy0))
        grid = {}
        for gi, rn in enumerate(("top", "mid", "bottom")):
            for gj, cn in enumerate(("left", "centre", "right")):
                sl = (slice(gi * H // 3, (gi + 1) * H // 3), slice(gj * W // 3, (gj + 1) * W // 3))
                ca = a[sl].sum()
                miss = (a[sl] & ~b[sl]).sum() / max(ca, 1); extra = (~a[sl] & b[sl]).sum() / max(ca, 1)
                if miss > 0.15 or extra > 0.15:
                    grid[f"{rn}-{cn}"] = f"missing {miss:.0%} / extra {extra:.0%}"
        res[v] = {"iou": round(float(iou), 3), "aspect": round(float(aspect), 3), "size": round(float(size), 2), "zones": grid}
        diff = np.ones((H, W, 3), np.float32)
        diff[a & b] = 0.6; diff[a & ~b] = (0.9, 0.15, 0.15); diff[~a & b] = (0.15, 0.35, 0.95)
        crop = sheet[v]["rgb"][cy0:cy1, cx0:cx1]
        ri = (np.arange(H) * crop.shape[0]) // H; ci = (np.arange(W) * crop.shape[1]) // W
        mcrop = mrgb[my0:my1, mx0:mx1]; mri = (np.arange(H) * mcrop.shape[0]) // H; mci = (np.arange(W) * mcrop.shape[1]) // W
        mimg = np.where(_norm(mm, H, W)[..., None], mcrop[mri][:, mci], 1.0)
        rows.append(np.concatenate([crop[ri][:, ci], np.ones((H, 4, 3)), mimg, np.ones((H, 4, 3)), diff], axis=1))
    if rows:
        w = max(r.shape[1] for r in rows)
        img = np.concatenate([np.pad(r, ((0, 6), (0, w - r.shape[1]), (0, 0)), constant_values=1) for r in rows], axis=0)
        save_rgb(out_png, img)
    for v, r in res.items():
        print(f"SCORE {name} {v:5s} IoU {r['iou']:.0%}  aspect x{r['aspect']:.2f}  best-fit size x{r['size']:.2f}  " + "; ".join(f"{k}: {t}" for k, t in r["zones"].items()))
    return res


# ----------------------------------------------------------------------------- detail comparison
def find_callouts(path, tol=0.11, boxes=None):
    """Bottom row of the sheet (the close-up boxes) -> list of rgb crops, left to right (last one is usually the
    colour swatches). Box frames are found by background gaps between them. Check the count! Boxes with very thin
    gaps merge - then pass boxes=[(x0, y0, x1, y1), ...] read from the sheet."""
    rgb = load_rgb(path)
    if boxes: return [rgb[y0:y1, x0:x1] for x0, y0, x1, y1 in boxes]
    fg, _ = fg_mask(rgb, tol=tol); H, W = fg.shape
    tops = [b for b, _ in find_views(rgb, fg)]
    y0 = max(b[3] for b in tops) if tops else int(0.55 * H)
    occ = fg[y0:].mean(1); start = y0 + int(np.argmax(occ > 0.01))
    col = fg[start:].mean(0) > 0.02
    segs, inside, s0, gap = [], False, 0, 0
    for x in range(W):
        if col[x]:
            if not inside: inside, s0 = True, x
            gap = 0
        elif inside:
            gap += 1
            if gap > 0.002 * W: segs.append((s0, x - gap + 1)); inside = False
    if inside: segs.append((s0, W))
    return [rgb[start:H, a:b] for a, b in segs if b - a > 0.05 * W]

def render_closeups(shots, size=360):
    """shots: list of (target (x,y,z), azimuth, elevation, distance, lens). Uses the current stage (call
    bk.setup_stage first). Returns list of rgb tiles."""
    sc = bpy.context.scene; old_cam = sc.camera
    old = (sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath, sc.render.film_transparent)
    sc.render.resolution_x = sc.render.resolution_y = size; sc.render.film_transparent = False
    cd = bpy.data.cameras.new("CT_Close"); cam = bpy.data.objects.new("CT_Close", cd); sc.collection.objects.link(cam)
    tiles = []
    for i, (tgt, az, el, dist, lens) in enumerate(shots):
        cd.lens = lens; t = Vector(tgt); a, e = math.radians(az), math.radians(el)
        cam.location = t + dist * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
        tmp = os.path.join(bpy.app.tempdir or os.environ.get("TEMP", "."), f"ct_close{i}.png")
        sc.render.filepath = tmp; sc.render.image_settings.file_format = 'PNG'
        bpy.ops.render.render(write_still=True); tiles.append(load_rgb(tmp))
    sc.camera = old_cam; bpy.data.objects.remove(cam); bpy.data.cameras.remove(cd)
    sc.render.resolution_x, sc.render.resolution_y, sc.render.filepath, sc.render.film_transparent = old
    return tiles

def detail_sheet(concept_path, shots, out_png, size=320, boxes=None):
    """The detail check: row 1 = the concept's close-up boxes, row 2 = model close-ups from matching angles.
    shots: one (target, azimuth, elevation, distance, lens) per callout box, same order (None = skip that box)."""
    calls = find_callouts(concept_path, boxes=boxes)
    pairs = [(c, s) for c, s in zip(calls, shots) if s is not None]
    tiles = render_closeups([s for _, s in pairs], size)
    def fit(img):
        h, w = img.shape[:2]; k = size / max(h, w)
        r = img[(np.arange(int(h * k)) / k).astype(int)][:, (np.arange(int(w * k)) / k).astype(int)]
        out = np.ones((size, size, 3), np.float32); oy, ox = (size - r.shape[0]) // 2, (size - r.shape[1]) // 2
        out[oy:oy + r.shape[0], ox:ox + r.shape[1]] = r; return out
    top = np.concatenate([np.pad(fit(c), ((4, 4), (4, 4), (0, 0)), constant_values=1) for c, _ in pairs], axis=1)
    bot = np.concatenate([np.pad(fit(t), ((4, 4), (4, 4), (0, 0)), constant_values=1) for t in tiles], axis=1)
    save_rgb(out_png, np.concatenate([top, bot], axis=0))
    return out_png


def face_check(target, out_png, dist=2.4, size=320, extra=()):
    """Face check from every angle a viewer actually uses - the face must read in ALL of them:
    front, 3/4 left, 3/4 right, side, from below (low viewport / game camera), far + level (Blender viewport).
    Call after bk.setup_stage. Eyes buried in blocks, a mouth gone flat from the side, glow bars reading as a grin
    from below - all show up here, not in the hero shot."""
    t = tuple(target)
    shots = [(t, 0, 6, dist, 50), (t, 35, 12, dist, 50), (t, -35, 12, dist, 50), (t, 80, 6, dist, 50),
             (t, 0, -25, dist, 50), (t, 15, 0, dist * 1.9, 50)] + list(extra)
    tiles = render_closeups(shots, size)
    save_rgb(out_png, np.concatenate([np.pad(x, ((3, 3), (3, 3), (0, 0)), constant_values=1) for x in tiles], axis=1))
    return out_png
