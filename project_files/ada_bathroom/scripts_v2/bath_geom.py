# ADA bathroom of unit ADA-1 (F3) AS IN THE FINAL REVIEW (ada_room plan v6 / cutaway v8, ada_room/scripts_v3/ada_remap.py).
# Units: inches. Origin = interior SW corner of the bath (world 796.46, -10.70 ft). X east, Y north, Z up.
W, D, H = 96.0, 101.5, 120.0          # interior 8'-0" x 8'-5 1/2", 10'-0" clear (assumed)
EXT, PART = 8.0, 6.0
SHW_X1, SHW_Y0 = 24.5, 38.4           # shower pan along the west wall, north end (798.5 ft / -7.5 ft)
DOOR = (20.0, 56.0, 80.0)
WHITE, TILE, SAGE, FROST, GLASS = '#FBFAF8', '#F2F1EE', '#C5D6C6', '#C2D1DC', '#D9E4EC'
BAR, WOOD, CHALK, PIPE = '#2E3236', '#C9B79F', '#E9E2D5', '#9AA0A4'
B = [
 ('cistern', 0, 9, 15, 7, 27, 30, WHITE),
 ('bowl', 7, 10.2, 0, 27.7, 25.8, 15, WHITE),
 ('seat', 7, 10, 15, 28, 26, 17.5, WHITE),
 ('flush', 5, 26.5, 27, 7, 29, 28.5, BAR),
 ('rear_bar', 1.5, 3.6, 33.25, 3, 32.4, 34.75, BAR),    # west wall
 ('side_bar', 5.5, 1.5, 33.25, 37.9, 3, 34.75, BAR),    # south wall
 ('tp', 30, 0, 19, 36, 5, 24, '#DADDE0'),
 ('lav', 68.9, 0, 29, 89.3, 20.4, 34, WHITE),
 ('faucet', 78, 2, 34, 80, 6, 40, BAR),
 ('pipe', 77.5, 0, 12, 80.5, 3, 29, PIPE),
 ('mirror', 69.5, 0, 40, 88.7, 0.6, 72, GLASS),
 ('showerhead', 0, 66.5, 72, 4.8, 72.5, 76, BAR),        # on the west wall
 ('valve', 0, 68, 42, 2, 71, 46, BAR),
 ('curtain', SHW_X1 - 0.5, SHW_Y0, 0, SHW_X1 + 0.5, D, 80, '#E7ECEF'),
 ('bench', 26.9, 90, 0, 91.7, D, 18, WOOD),             # along the north wall
 ('towel', 94.5, 66, 44, 96, 88, 45.5, BAR),
 ('hook', 94, 60, 46, 96, 61.5, 48, BAR),
]
