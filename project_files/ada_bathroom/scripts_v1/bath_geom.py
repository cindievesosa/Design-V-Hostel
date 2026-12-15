# ADA bathroom of unit ADA-1 (F3), shower moved to the north wall (v1 proposal).
# Units: inches. Origin = interior SW corner of the bath. X east (0..96), Y north (0..101.5), Z up (floor 0).
# World: bath interior x 796.46..804.46 ft, y -10.70..-2.24 ft (from ada_room/scripts_v3 + plan v6).
W, D, H = 96.0, 101.5, 120.0          # interior 8'-0" x 8'-5 1/2", 10'-0" clear (assumed)
EXT, PART = 8.0, 6.0                  # unit wall (CLT sandwich, simplified) / partition
SHW_Y0 = D - 30.0                     # roll-in shower 60" x 30" along north wall
DOOR = (20.0, 56.0, 80.0)             # opening in east partition y0, y1, head height (3'-0" clear)

WHITE, TILE, SAGE, FROST, GLASS = '#FBFAF8', '#F2F1EE', '#C5D6C6', '#C2D1DC', '#D9E4EC'
BAR, WOOD, CHALK, PIPE = '#2E3236', '#C9B79F', '#E9E2D5', '#9AA0A4'

# box: (name, x0,y0,z0,x1,y1,z1, colour)
B = [
 # toilet: rear = west wall, centreline y 18, seat 17.5
 ('cistern', 0, 8, 15, 8, 28, 30, WHITE),
 ('bowl', 8, 10.5, 0, 28, 25.5, 15, WHITE),
 ('seat', 8, 10, 15, 28.5, 26, 17.5, WHITE),
 ('flush', 6, 26.5, 27, 8, 29, 28.5, BAR),
 ('rear_bar', 1.5, 6, 33.25, 3, 42, 34.75, BAR),        # 36" long, 12"/24" each side of CL
 ('side_bar', 12, 1.5, 33.25, 54, 3, 34.75, BAR),       # 42" long, 12" from rear wall
 ('tp', 35, 0, 19, 41, 5, 24, '#DADDE0'),               # 7" in front of bowl, 21" high
 # lavatory (south wall), forward approach
 ('lav', 67, 0, 29, 91, 20, 34, WHITE),
 ('faucet', 78, 2, 34, 80, 6, 40, BAR),
 ('pipe', 77.5, 0, 12, 80.5, 3, 29, PIPE),
 ('mirror', 69, 0, 40, 89, 0.6, 72, GLASS),
 # roll-in shower (north wall)
 ('stub', 60, SHW_Y0, 0, 64, D, H, TILE),               # end wall opposite the seat
 ('seat_sh', 0, SHW_Y0 + 3, 17, 16, D, 19, WOOD),        # folding seat on west end wall, 16" deep
 ('ctrl', 19, D - 2.5, 40, 25, D, 46, BAR),             # controls 43" high, 22" from seat wall
 ('slidebar', 26.5, D - 2, 38, 27.5, D, 78, BAR),        # hand shower slide bar, 59" hose
 ('head', 25, D - 5, 70, 29, D - 2, 74, BAR),
 ('back_bar', 18, D - 3, 33.25, 54, D - 1.5, 34.75, BAR), # back wall, not above seat, 6" max from end
 ('end_bar', 57, 77.5, 33.25, 58.5, D - 1.5, 34.75, BAR), # wall opposite seat (west face of stub)
 ('rod', 0, SHW_Y0 - 0.5, 80, 60, SHW_Y0 + 0.5, 81, BAR),
 ('drain', 18, SHW_Y0 + 2, 0, 58, SHW_Y0 + 4, 0.3, '#8E969B'),
 # accessories on the partition (west face), 15-48" high
 ('towel', 64, 75, 44, 65.5, 97, 45.5, BAR),               # on the shower end wall, east face
 ('hook', 94, 62, 46, 96, 63.5, 48, BAR),
]
# clear floor spaces (x0,y0,x1,y1,label)
CLR = [
 (0, 0, 56, 60, 'WC CLEAR 60" x 56"'),
 (64, 0, 94, 48, 'LAV 30" x 48"'),
 (0, SHW_Y0 - 30, 60, SHW_Y0, 'SHOWER CLEAR 30" x 60"'),
]
TURN = (62.0, 40.0, 30.0)   # 60" turning circle
