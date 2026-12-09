"""Top-down render of a .3mf using only what the file says: each part's mesh and its 3MF colour."""
import io, sys, zipfile, numpy as np, lib3mf
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.patches import Patch

W = lib3mf.get_wrapper()
pairs = sys.argv[2:]
fig, axes = plt.subplots(len(pairs) // 2, 1, figsize=(9, 3.2 * (len(pairs) // 2)), dpi=150)
axes = np.atleast_1d(axes)
for ax, (zp, title) in zip(axes, zip(pairs[::2], pairs[1::2])):
    outer = zipfile.ZipFile(zp)
    raw = outer.read([n for n in outer.namelist() if n.endswith(".3mf")][0])
    m = W.CreateModel(); r = m.QueryReader("3mf"); r.ReadFromBuffer(list(raw))
    cols = {}
    g = m.GetColorGroups()
    while g.MoveNext():
        gg = g.GetCurrentColorGroup()
        for pid in gg.GetAllPropertyIDs():
            c = gg.GetColor(pid); cols[(gg.GetResourceID(), pid)] = (c.Red / 255, c.Green / 255, c.Blue / 255)
    o = m.GetMeshObjects(); legend = []
    while o.MoveNext():
        x = o.GetCurrentMeshObject()
        v = np.array([p.Coordinates[0:3] for p in x.GetVertices()]); f = np.array([t.Indices[0:3] for t in x.GetTriangleIndices()])
        rid, pid, has = x.GetObjectLevelProperty(); col = cols[(rid, pid)]
        tri = v[f]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); up = n[:, 2] > 1e-9
        ax.add_collection(PolyCollection(tri[up][:, :, :2], facecolors=[col], edgecolors=[col], linewidths=0.2))
        legend.append(Patch(facecolor=col, edgecolor="#888", label=f"{x.GetName()}"))
    ax.set_aspect("equal"); ax.autoscale(); ax.axis("off"); ax.set_title(title, fontsize=11)
    ax.legend(handles=legend, loc="center left", bbox_to_anchor=(1.0, 0.5), fontsize=8, frameon=False)
plt.tight_layout(); plt.savefig(sys.argv[1], facecolor="white", bbox_inches="tight")
