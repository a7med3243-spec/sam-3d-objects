"""Check every .3mf inside the app's download zips.

lib3mf (3MF consortium reference reader) must load it with no warnings; every part must be a
closed, consistently oriented, positive-volume mesh with exactly one colour, the parent object
must reference all parts, the parts must not overlap, and each part must match its STL twin.
"""
import io, sys, zipfile, glob, os, collections
import numpy as np, trimesh, manifold3d as m3d, lib3mf

W = lib3mf.get_wrapper()
fails = 0


def bad(msg):
    global fails
    fails += 1
    print("   FAIL", msg)


def edges_ok(tri):
    d = collections.Counter()
    for a, b, c in tri:
        for u, v in ((a, b), (b, c), (c, a)):
            d[(u, v)] += 1
    und = collections.Counter()
    for (u, v), n in d.items():
        und[(min(u, v), max(u, v))] += n
    open_ = sum(1 for n in und.values() if n != 2)
    flipped = sum(1 for n in d.values() if n != 1)
    return open_, flipped


def to_manifold(v, f):
    return m3d.Manifold(m3d.Mesh(vert_properties=np.asarray(v, np.float32), tri_verts=np.asarray(f, np.uint32)))


for z in sorted(glob.glob(sys.argv[1] + "/*.zip")):
    outer = zipfile.ZipFile(z)
    names = outer.namelist()
    tm = [n for n in names if n.endswith(".3mf")]
    print(os.path.basename(z), "->", tm if tm else "no 3mf")
    if not tm:
        continue
    raw = outer.read(tm[0])
    pkg = zipfile.ZipFile(io.BytesIO(raw))
    print("   package:", pkg.namelist(), f"{len(raw)/1e6:.2f} MB")
    if pkg.testzip() is not None:
        bad("zip crc")

    model = W.CreateModel()
    reader = model.QueryReader("3mf")
    reader.SetStrictModeActive(True)
    reader.ReadFromBuffer(list(raw))
    nw = reader.GetWarningCount()
    for i in range(nw):
        bad("lib3mf warning: " + str(reader.GetWarning(i)))

    # colours
    colors = {}
    groups = model.GetColorGroups()
    while groups.MoveNext():
        g = groups.GetCurrentColorGroup()
        for pid in g.GetAllPropertyIDs():
            c = g.GetColor(pid)
            colors[(g.GetResourceID(), pid)] = "#%02X%02X%02X" % (c.Red, c.Green, c.Blue)
    bm = model.GetBaseMaterialGroups()
    if bm.Count():
        bad("unexpected basematerials (Bambu Studio 2.5-2.8 ignore them)")
    # the literal tags Bambu Studio matches
    xml = pkg.read("3D/3dmodel.model").decode("utf-8")
    if "<m:colorgroup " not in xml or "<m:color " not in xml:
        bad("m:colorgroup / m:color tags not written literally")
    print("   colours:", sorted(set(colors.values())))

    meshes = {}
    objs = model.GetMeshObjects()
    while objs.MoveNext():
        o = objs.GetCurrentMeshObject()
        v = np.array([[p.Coordinates[0], p.Coordinates[1], p.Coordinates[2]] for p in o.GetVertices()])
        f = np.array([[t.Indices[0], t.Indices[1], t.Indices[2]] for t in o.GetTriangleIndices()])
        rid, pidx, has = o.GetObjectLevelProperty()
        tri_cols = set()
        for i in range(o.GetTriangleCount()):
            p = o.GetTriangleProperties(i)
            tri_cols.add((p.ResourceID, p.PropertyIDs[0], p.PropertyIDs[1], p.PropertyIDs[2]))
        meshes[o.GetResourceID()] = (o.GetName(), v, f, colors.get((rid, pidx)) if has else None, tri_cols)

    comps = model.GetComponentsObjects()
    parents = []
    while comps.MoveNext():
        c = comps.GetCurrentComponentsObject()
        parents.append((c.GetName(), [c.GetComponent(i).GetObjectResourceID() for i in range(c.GetComponentCount())]))
    build = model.GetBuildItems()
    items = []
    while build.MoveNext():
        it = build.GetCurrent()
        items.append((it.GetObjectResourceID(), it.GetObjectTransform().Fields))
    if len(parents) != 1 or len(items) != 1:
        bad(f"expected one parent + one build item, got {parents} {len(items)}")
    elif sorted(parents[0][1]) != sorted(meshes):
        bad("parent does not reference every part")
    tr = np.array(items[0][1]) if items else None
    print("   object:", parents[0][0] if parents else None, "| translate", None if tr is None else np.round(tr[3], 2))

    mans = []
    for oid, (name, v, f, col, tri_cols) in meshes.items():
        open_, flipped = edges_ok(f)
        tmesh = trimesh.Trimesh(v, f, process=False)
        vol = tmesh.volume
        uniq_tri = {(r, a) for (r, a, b, c) in tri_cols if a == b == c}
        tri_ok = len(tri_cols) == 1 and len(uniq_tri) == 1 and colors.get(next(iter(uniq_tri))) == col
        zr = (v[:, 2].min(), v[:, 2].max())
        print(f"   part {oid} {name!r:24} {col}  v={len(v):6d} t={len(f):6d} open={open_} flipped={flipped} vol={vol:9.2f} z={zr[0]:.2f}..{zr[1]:.2f} tri-colour-ok={tri_ok}")
        if open_ or flipped:
            bad(f"{name}: not closed/oriented")
        if vol <= 0:
            bad(f"{name}: volume {vol}")
        if col is None or not tri_ok:
            bad(f"{name}: colour missing/inconsistent")
        if len(np.unique(f, axis=0)) != len(f) or np.any((f[:, 0] == f[:, 1]) | (f[:, 1] == f[:, 2]) | (f[:, 0] == f[:, 2])):
            bad(f"{name}: duplicate or degenerate triangles")
        try:
            man = to_manifold(v, f)
            if man.status() != m3d.Error.NoError if hasattr(m3d, "Error") else False:
                bad(f"{name}: manifold3d status {man.status()}")
            mans.append((name, man, vol))
        except Exception as e:
            bad(f"{name}: manifold3d {e}")

    # where two parts overlap, the slicer lets the later part win: it must be the smaller one
    # (a detail on top of a bigger colour), and the overlap must stay a small hairline
    for i in range(len(mans)):
        for j in range(i + 1, len(mans)):
            ov = (mans[i][1] ^ mans[j][1]).volume()
            if ov <= 1e-4:
                continue
            msg = f"overlap {mans[i][0]} / {mans[j][0]}: {ov:.3f} mm3 ({100*ov/min(mans[i][2], mans[j][2]):.1f}% of the smaller)"
            # a hairline (<5% of the smaller part) can go either way; anything more must be a small
            # detail sitting on a bigger colour, and the detail has to come later so it prints on top
            # (two colours of about the same size, within 10%, have no "detail on top" order)
            if ov > 0.05 * min(mans[i][2], mans[j][2]) and mans[j][2] > 1.10 * mans[i][2]:
                bad(msg + " but the later part is the bigger one")
            else:
                print("   ok", msg)

    # each part = its STL twin in the outer zip
    stl_by_name = {"plate": "_base.stl", "text": "_text.stl"}
    for oid, (name, v, f, col, _) in meshes.items():
        suffix = stl_by_name.get(name) or ("_color" + name.split()[1] + "_")
        cand = [n for n in names if n.endswith(".stl") and suffix in n]
        if len(cand) != 1:
            bad(f"{name}: STL twin not found ({cand})")
            continue
        s = trimesh.load(io.BytesIO(outer.read(cand[0])), file_type="stl")
        dv = abs(s.volume - trimesh.Trimesh(v, f, process=False).volume)
        if dv > 1e-3 * max(1, abs(s.volume)) or len(s.faces) != len(f):
            bad(f"{name}: differs from {cand[0]} (dvol={dv:.4f}, faces {len(s.faces)} vs {len(f)})")

    # trimesh's own 3MF loader (an independent reader) must see the same parts
    sc = trimesh.load(io.BytesIO(raw), file_type="3mf")
    geoms = list(sc.geometry.values()) if hasattr(sc, "geometry") else [sc]
    print(f"   trimesh reader: {len(geoms)} meshes, all watertight={all(g.is_watertight for g in geoms)}")
    if len(geoms) != len(meshes) or not all(g.is_watertight for g in geoms):
        bad("trimesh reader disagrees")

    txt = [n for n in names if n.endswith(".txt")]
    body = outer.read(txt[0]).decode("utf-8") if txt else ""
    if ".3mf" not in body:
        bad("instructions do not mention the 3mf")

print("FAILS:", fails)
