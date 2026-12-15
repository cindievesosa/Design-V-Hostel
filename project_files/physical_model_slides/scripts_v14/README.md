# v14 / v15
scripts_v13 render + overall silhouette outline: render with ?s=1b&mask=1 (black meshes, no lines) -> mask.png, then outline.py render.png mask.png out.png N (flood-fills outside, rings the outer silhouette only, holes ignored). v14 N=3 px, v15 N=6 px (at 3400 px wide).
