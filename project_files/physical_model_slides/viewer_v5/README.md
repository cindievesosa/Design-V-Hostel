# Viewer v5 (10 Dec)
v4 + the 3D-printed cores (6 pieces) in their built positions, with a "Printed cores" toggle.
Geometry = core_prints/Core_Prints_Both_Cores_1-8in_v2.3dm layer "CORES ASSEMBLED" (same meshes as stl_v2, 1628/1574/236 triangles; v3 STEP is the same pieces as B-rep).
python3 export_cores.py <v2.3dm> cores_data.js  (mm / 3.175 -> ft, viewer coords x = plan x - 877), then the JS is inlined as const CORES before the importmap.
