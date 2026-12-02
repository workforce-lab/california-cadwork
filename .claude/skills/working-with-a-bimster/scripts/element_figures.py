# One figure per IFC element, for showing a BIMster which element is meant.
# Each figure has three panels: a plan of the whole model with the element in red, a zoomed plan with the
# neighbours that overlap it in colours and a legend of their names, and a 3D view with height exaggerated.
#
# Usage:
#   python -I element_figures.py MODEL.ifc OUT_DIR ID [ID ...] [--names NAMES.json] [--ref LINE.npy --ref-label RW3]
#                                [--start 1] [--cache GEOM.pkl] [--context-limit 1000]
#   ID         an entity number (#387802 or 387802) or a GlobalId (22-character IFC form or {uuid} form)
#   NAMES.json {GlobalId in {uuid} form: name or [name, ...]} of the live model, so that neighbours carry the
#              names the BIMster sees now; elements not in it keep the Name in MODEL.ifc
#   LINE.npy   an n x 2 (or wider) array of x, y points of a reference line drawn in black, such as a wall face
#   --start    the number of the first figure; files are written as fig01_<entity>.png, fig02_..., in ID order
#   --cache    a pickle of the model's world geometry, made on the first run and read on later runs
#   --context-limit  elements wider than this many metres in plan (aerial meshes, context terrain) are left out
#                    of the plan of the whole model, so that the corridor stays visible
import argparse, json, os, pickle, sys, uuid
import multiprocessing
import numpy as np
import ifcopenshell, ifcopenshell.geom as geom, ifcopenshell.guid as ifcguid
import ifcopenshell.util.element as ue
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


def braced(gid22):
    return '{%s}' % uuid.UUID(ifcguid.expand(gid22))


def load_geometry(model, cache):
    if cache and os.path.exists(cache):
        return pickle.load(open(cache, 'rb'))
    s = geom.settings(); s.set('use-world-coords', True)
    it = geom.iterator(s, model, multiprocessing.cpu_count())
    out = {}
    if it.initialize():
        while True:
            sh = it.get(); e = model.by_id(sh.id)
            if e.is_a('IfcElement'):
                out[sh.id] = dict(gid=braced(e.GlobalId), name=e.Name or '', cls=e.is_a(),
                                  v=np.array(sh.geometry.verts, dtype=np.float32).reshape(-1, 3),
                                  f=np.array(sh.geometry.faces, dtype=np.int32).reshape(-1, 3))
            if not it.next(): break
    if cache: pickle.dump(out, open(cache, 'wb'))
    return out


def resolve(model, ident):
    ident = ident.lstrip('#')
    if ident.isdigit(): return int(ident)
    if ident.startswith('{'):
        ident = ifcguid.compress(uuid.UUID(ident.strip('{}')).hex)
    return model.by_guid(ident).id()


def place(model, eid):
    e = model.by_id(eid); c = ue.get_container(e)
    b = c.Decomposes[0].RelatingObject if c and c.Decomposes else None
    return '%s / %s' % (b.Name if b else '-', c.Name if c else '-')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('model'); ap.add_argument('out'); ap.add_argument('ids', nargs='+')
    ap.add_argument('--names'); ap.add_argument('--ref'); ap.add_argument('--ref-label', default='')
    ap.add_argument('--start', type=int, default=1); ap.add_argument('--cache')
    ap.add_argument('--context-limit', type=float, default=1000.0)
    a = ap.parse_args()
    m = ifcopenshell.open(a.model)
    G = load_geometry(m, a.cache)
    names = {}
    if a.names:
        for k, v in json.load(open(a.names)).items(): names[k] = v[0] if isinstance(v, list) else v
    cur = lambda e: names.get(e['gid'], e['name']) or '(no name)'
    ref = np.load(a.ref)[:, :2] if a.ref else None
    big = set(); ctx = []
    for k, e in G.items():
        T = e['v'][e['f']][:, :, :2]; ctx.append((k, T))
        P = T.reshape(-1, 2)
        if (P.max(0) - P.min(0)).max() > a.context_limit: big.add(k)
    allT = np.concatenate([T for k, T in ctx if k not in big])
    lo_all = allT.reshape(-1, 2).min(0) - 30; hi_all = allT.reshape(-1, 2).max(0) + 30
    os.makedirs(a.out, exist_ok=True)
    for n_fig, ident in enumerate(a.ids, start=a.start):
        tid = resolve(m, ident); e = G[tid]; v = e['v']; T3 = v[e['f']]; T = T3[:, :, :2]
        lo = v.min(0); hi = v.max(0); c = (lo + hi) / 2; d = hi - lo
        label = '%s (#%d)' % (cur(e), tid)
        fig = plt.figure(figsize=(18, 7.2), dpi=100)
        fig.suptitle('Fig. %d: %s  |  %s, %s  |  GlobalId %s' % (n_fig, label, place(m, tid), e['cls'], e['gid']), fontsize=11)
        # plan of the whole model
        ax = fig.add_subplot(1, 3, 1)
        ax.add_collection(PolyCollection(allT, facecolors='0.72', edgecolors='none'))
        if ref is not None:
            ax.plot(ref[:, 0], ref[:, 1], 'k-', lw=2.5)
            if a.ref_label: ax.text(*ref[len(ref) // 2], '  ' + a.ref_label, fontsize=10, weight='bold')
        ax.add_collection(PolyCollection(T, facecolors='red', edgecolors='red', lw=1.0))
        ax.annotate(label, c[:2], xytext=(-60, 40), textcoords='offset points', color='red', fontsize=10,
                    weight='bold', arrowprops=dict(arrowstyle='->', color='red', lw=1.5))
        mg = 0.25 * max(d[0], d[1], 10)
        x0, x1, y0, y1 = lo[0] - mg, hi[0] + mg, lo[1] - mg, hi[1] + mg
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec='blue', lw=1.5))
        ax.set_xlim(lo_all[0], hi_all[0]); ax.set_ylim(lo_all[1], hi_all[1]); ax.set_aspect('equal')
        ax.set_title('Plan of the model; red = this element; blue box = zoom', fontsize=10)
        ax.set_xlabel('x (m)'); ax.set_ylabel('y (m)'); ax.tick_params(labelsize=8)
        # zoom: neighbours clipped to the box; the 8 that overlap the element most get colours and a legend
        ax = fig.add_subplot(1, 3, 2)
        near = []
        for k, Tk in ctx:
            if k == tid or k in big: continue
            cen = Tk.mean(1)
            keep = (cen[:, 0] > x0) & (cen[:, 0] < x1) & (cen[:, 1] > y0) & (cen[:, 1] < y1)
            if keep.any():
                ck = cen[keep]
                score = ((ck[:, 0] > lo[0]) & (ck[:, 0] < hi[0]) & (ck[:, 1] > lo[1]) & (ck[:, 1] < hi[1])).sum()
                near.append((score, k, keep))
        near.sort(key=lambda t: -t[0])
        named = {}
        for score, k, keep in near:
            nn = cur(G[k])
            if score > 0 and nn not in named and len(named) < 8: named[nn] = plt.cm.tab10.colors[len(named)]
        for score, k, keep in near:
            col = named.get(cur(G[k]))
            ax.add_collection(PolyCollection(G[k]['v'][G[k]['f']][keep][:, :, :2],
                                             facecolors=(col + (0.35,)) if col else (0.85, 0.85, 0.85, 1),
                                             edgecolors='0.55', lw=0.15))
        ax.add_collection(PolyCollection(T, facecolors=(1, 0, 0, 0.75), edgecolors='darkred', lw=0.6))
        handles = [plt.Rectangle((0, 0), 1, 1, fc=(1, 0, 0, 0.75), ec='darkred', label=label + ' (this element)')]
        handles += [plt.Rectangle((0, 0), 1, 1, fc=col + (0.5,), ec='0.4', label=nn[:40]) for nn, col in named.items()]
        ax.legend(handles=handles, loc='upper left', fontsize=7, framealpha=0.9)
        if ref is not None: ax.plot(ref[:, 0], ref[:, 1], 'k-', lw=2.5)
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect('equal')
        ax.set_title('Zoom: %.0f x %.0f m, centre x %.0f y %.0f' % (d[0], d[1], c[0], c[1]), fontsize=10)
        ax.set_xlabel('x (m)'); ax.set_ylabel('y (m)'); ax.tick_params(labelsize=8)
        # 3D view
        ax = fig.add_subplot(1, 3, 3, projection='3d')
        for score, k, keep in near:
            col = named.get(cur(G[k]))
            ax.add_collection3d(Poly3DCollection(G[k]['v'][G[k]['f']][keep],
                                                 facecolors=(col + (0.25,)) if col else (0.6, 0.6, 0.6, 0.10),
                                                 edgecolors='none'))
        ax.add_collection3d(Poly3DCollection(T3, facecolors=(1, 0, 0, 0.8), edgecolors='darkred', lw=0.3))
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_zlim(lo[2] - 2, hi[2] + 2)
        ax.set_box_aspect((x1 - x0, y1 - y0, max(8 * (hi[2] - lo[2] + 4), 0.15 * (x1 - x0))))
        ax.view_init(elev=28, azim=-60); ax.tick_params(labelsize=7)
        ttl = '3D view, height exaggerated; z %.1f to %.1f m' % (lo[2], hi[2])
        if ref is not None:
            q = v[:: max(1, len(v) // 300), :2]
            ttl += '; %.0f m from %s' % (min(np.hypot(*(ref - p).T).min() for p in q), a.ref_label or 'the line')
        ax.set_title(ttl, fontsize=10)
        fn = os.path.join(a.out, 'fig%02d_%d.png' % (n_fig, tid))
        fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(fn); plt.close(fig)
        print('Fig. %d: %s -> %s' % (n_fig, label, fn))


if __name__ == '__main__':
    main()
