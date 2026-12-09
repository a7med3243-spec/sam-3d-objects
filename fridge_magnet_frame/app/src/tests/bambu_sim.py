"""Mimic Bambu Studio 2.8's 3MF reader (bbs_3mf.cpp) on our files: a non-namespace-aware expat
parser matching the literal tags "m:colorgroup", "m:color", "object", "triangle", "component",
per-triangle colour from pid/p1 or the object's pid/pindex, colour data kept only when every
triangle has one, and colour strings decoded like convert_color_string_to_rgba()."""
import io, sys, glob, zipfile, xml.parsers.expat, re

def rgba(s):
    h = s[1:] if s.startswith("#") else s
    return tuple(int(h[i:i + 2], 16) for i in range(0, len(h), 2)) if len(h) in (6, 8) and re.fullmatch(r"[0-9A-Fa-f]+", h) else None

total_bad = 0
for z in sorted(glob.glob(sys.argv[1] + "/*.zip")):
    outer = zipfile.ZipFile(z); tm = [n for n in outer.namelist() if n.endswith(".3mf")]
    if not tm: continue
    xmltext = zipfile.ZipFile(io.BytesIO(outer.read(tm[0]))).read("3D/3dmodel.model")
    groups, cur_group, objs, cur, app = {}, None, {}, None, ""
    meta = [None]
    def start(name, a):
        global cur_group, cur
        if name == "metadata": meta[0] = a.get("name")
        elif name == "m:colorgroup": cur_group = int(a["id"]); groups[cur_group] = []
        elif name == "m:color": groups[cur_group].append(a.get("color", ""))
        elif name == "object":
            cur = objs[int(a["id"])] = {"name": a.get("name", ""), "pid": int(a.get("pid", -1)), "pindex": int(a.get("pindex", -1)), "tris": 0, "cols": [], "comps": []}
        elif name == "triangle":
            cur["tris"] += 1
            pid = int(a["pid"]) if "pid" in a else cur["pid"]
            if pid >= 0:
                idx = []
                for k in ("p1", "p2", "p3"):
                    if k in a: idx.append(int(a[k]))
                    elif cur["pindex"] >= 0: idx.append(cur["pindex"])
                    else: idx.append(idx[0])
                cur["cols"].append((pid, tuple(idx)))
        elif name == "component": cur["comps"].append(int(a["objectid"]))
    def chars(d):
        global app
        if meta[0] == "Application": app += d
    def end(name):
        if name == "metadata": meta[0] = None
    p = xml.parsers.expat.ParserCreate(); p.StartElementHandler = start; p.CharacterDataHandler = chars; p.EndElementHandler = end
    p.Parse(xmltext, True)
    is_bbl = app.startswith("BambuStudio-")
    bad = []
    if is_bbl: bad.append("would be treated as a Bambu project")
    parent = [o for o in objs.values() if o["comps"]]
    vols = []
    for oid in (parent[0]["comps"] if parent else []):
        o = objs[oid]
        keep = (not is_bbl) and len(o["cols"]) == o["tris"]
        used = {groups.get(pid, [""] * 99)[i[0]] if pid in groups and i[0] < len(groups[pid]) else None for pid, i in o["cols"]}
        dec = {c: rgba(c) for c in used if c is not None}
        if not keep or None in used or any(v is None for v in dec.values()) or len(used) != 1:
            bad.append(f"{o['name']}: colour data dropped or undecodable ({len(o['cols'])}/{o['tris']}, {used})")
        vols.append((o["name"], next(iter(used)) if used else None))
    total_bad += len(bad)
    print(f"{z.split('/')[-1]:34} app={app!r} type={'BBS' if is_bbl else 'From_Other'} volumes={vols}" + ("" if not bad else "  BAD " + "; ".join(bad)))
print("problems:", total_bad)
