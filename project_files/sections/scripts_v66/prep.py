import os
# v38: cleaned solids -> planar facets, feature edges (true creases + outlines only, no seams) and corrugation ribs,
# packed for the three.js facet-ID renders (view_id.html). out: sc38/{geo,idc}_{o,g}.bin, sc38/meta.pkl
import pickle, os, numpy as np, collections
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
os.makedirs('sc38', exist_ok=True)
O = [o for o in pickle.load(open('clean.pkl', 'rb')) if not o.get('noview') and o['kind'] != 'plant' and not (o['layer'].startswith('11') and o['layer'].split('::')[-1] in ('seats + chairs', 'tables'))]   # v39: plans v80 removed the F1 cafe furniture (grid 1-2)   # v39: cafe planting drawn as CAD plants in vec.py
# v44 (Cindi): no white back wall in the lift shafts - the background shows through the cores
import json as _json
OPEN_LIFTS = os.environ.get('OPEN_LIFTS', '0') == '1'   # v66 (Cindi 09:25): solid wall behind the elevators again (v44 open shafts read wrong); OPEN_LIFTS=1 = v44 look
for s_ in (_json.load(open('elevators.json'))['shafts'] if OPEN_LIFTS else []):
    for o in O:
        if not o['layer'].startswith('03'): continue
        V = o['V']; Fv = V[o['F']]
        Nn = np.cross(Fv[:, 1] - Fv[:, 0], Fv[:, 2] - Fv[:, 0]); Nn = np.abs(Nn[:, 1]) / np.maximum(np.linalg.norm(Nn, axis=1), 1e-12)
        back = ((Fv[:, :, 1].max(1) <= 31.1) | ((Fv[:, :, 1].max(1) <= 40.0) & (Nn > 0.9))) & (Fv[:, :, 0].min(1) >= s_['x0'] - 0.6) & (Fv[:, :, 0].max(1) <= s_['x1'] + 0.6) & (Fv[:, :, 2].min(1) > -6.5)
        if back.any(): o['F'] = o['F'][~back]; print('lift back wall faces dropped', int(back.sum()), o['layer'].split('::')[-1])
O.append(dict(layer='GROUND', col='#F4F4F2', op=1, kind='ground', grp='Ground', part='body', solid=False,
              V=np.array([[-130, -20, -0.05], [130, -20, -0.05], [130, 95, -0.05], [-130, 95, -0.05]], np.float32), F=np.array([[0, 1, 2], [0, 2, 3]], np.int32)))
# global weld per object
Vs = []; Fs = []; ob = []; off = 0
for i, o in enumerate(O):
    V = o['V'].astype(np.float64); F = o['F'].astype(np.int64)
    Vs.append(np.c_[np.full(len(V), i), np.round(V * 1e4)]); Fs.append(F + off); ob.append(np.full(len(F), i)); off += len(V)
K = np.concatenate(Vs).astype(np.int64); F = np.concatenate(Fs); TO = np.concatenate(ob)
U, inv = np.unique(K, axis=0, return_inverse=True); inv = inv.reshape(-1); F = inv[F]; P = U[:, 1:] / 1e4
P0, P1, P2 = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; N = np.cross(P1 - P0, P2 - P0); A = np.linalg.norm(N, axis=1)
ok = A > 1e-9; F, TO, N, A = F[ok], TO[ok], N[ok], A[ok]; N = N / A[:, None]; Dp = (N * P[F[:, 0]]).sum(1)
T = len(F); print('tris', T, 'objects', len(O))
E = np.sort(np.stack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1).reshape(-1, 2), axis=1); ET = np.repeat(np.arange(T), 3)
ue, einv, ecnt = np.unique(E, axis=0, return_inverse=True, return_counts=True); einv = einv.reshape(-1)
order = np.argsort(einv, kind='stable'); es = einv[order]; ts = ET[order]
first = np.r_[0, np.nonzero(np.diff(es))[0] + 1]
t1 = ts[first]; t2 = np.where(ecnt >= 2, ts[np.minimum(first + 1, len(ts) - 1)], -1)
two = t2 >= 0
cop = np.zeros(len(ue), bool)
cop[two] = ((N[t1[two]] * N[t2[two]]).sum(1) > 0.99995) & (np.abs(Dp[t1[two]] - Dp[t2[two]]) < 2e-3) & (TO[t1[two]] == TO[t2[two]]) & (ecnt[two] == 2)
g = coo_matrix((np.ones(cop.sum()), (t1[cop], t2[cop])), shape=(T, T))
nf, FAC = connected_components(g, directed=False); print('facets', nf)
feat = ~cop & ~((ecnt == 2) & two & (FAC[t1] == FAC[np.maximum(t2, 0)]))
EA = P[ue[feat, 0]].astype(np.float32); EB = P[ue[feat, 1]].astype(np.float32)
f1 = FAC[t1[feat]]; f2 = np.where(two[feat], FAC[np.maximum(t2[feat], 0)], -1)
FO = np.zeros(nf, np.int64); FO[FAC] = TO; FN = np.zeros((nf, 3)); FN[FAC] = N; FD = np.zeros(nf); FD[FAC] = Dp   # facet planes (for depth)
print('feature edges', len(EA))
# corrugation ribs on unit skins (vertical faces of 'skin' kind): vertical lines every 0.6 ft, clipped to the facet
RA = []; RB = []; RF = []
skinfac = np.unique(FAC[np.array([O[t]['kind'] == 'skin' for t in TO]) & (np.abs(N[:, 2]) < 0.02)])
for f in skinfac:
    tri = np.nonzero(FAC == f)[0]; n = FN[f]; h = np.array([-n[1], n[0], 0.0]); h /= np.linalg.norm(h)
    poly = unary_union([Polygon(np.c_[P[F[t]] @ h, P[F[t]][:, 2]]).buffer(1e-4) for t in tri]).buffer(-1e-4)
    if poly.is_empty: continue
    b = poly.bounds; o0 = P[F[tri[0], 0]]; base = o0 - (o0 @ h) * h
    for s in np.arange(np.ceil(b[0] / 0.6) * 0.6, b[2], 0.6):
        seg = LineString([(s, b[1] - 1), (s, b[3] + 1)]).intersection(poly.buffer(-0.02))
        for q in getattr(seg, 'geoms', [seg]):
            if q.geom_type != 'LineString' or q.length < 0.05: continue
            (sa, za), (sb, zb) = q.coords[0], q.coords[-1]
            pa = base + sa * h; pa[2] = za; pb = base + sb * h; pb[2] = zb
            RA.append(pa); RB.append(pb); RF.append(f)
print('ribs', len(RA))
# pack: per-vertex facet id colour (id+1, 24 bit), opaque and glass separately
glass = np.array([O[t]['op'] < 1 for t in TO])
for nm, m in (('o', ~glass), ('g', glass)):
    pos = P[F[m]].astype(np.float32).reshape(-1); fid = FAC[m] + 1
    c = np.stack([(fid >> 16) & 255, (fid >> 8) & 255, fid & 255], 1).astype(np.uint8)
    pos.tofile(f'sc38/geo_{nm}.bin'); np.repeat(c, 3, axis=0).reshape(-1).tofile(f'sc38/idc_{nm}.bin')
    print(nm, m.sum())
OBJ = [{k: o[k] for k in ('layer', 'col', 'op', 'kind', 'grp', 'part', 'solid')} for o in O]
pickle.dump(dict(OBJ=OBJ, FO=FO, FN=FN, FD=FD, EA=EA, EB=EB, f1=f1, f2=f2, RA=np.array(RA, np.float32).reshape(-1, 3), RB=np.array(RB, np.float32).reshape(-1, 3), RF=np.array(RF, np.int64)), open('sc38/meta.pkl', 'wb'))
