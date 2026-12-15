import sys
from PIL import Image, ImageDraw, ImageFont
R='/home/user/cindievesosa/design-v-hostel/'; P='/mnt/project-files/'
items=[
("A1","Plans F3-F5 v97 shadow backdrop (deck: v82/v93)",P+'stair_cores/Floor_3_Plan_v97.png'),
("A2","F1 plan with people v2 (deck: plain v92)",P+'plan_people/Floor_1_Plan_v92_people_v2.png'),
("A3","Tree concept, tree only v8 (deck: v7)",P+'concept/Tree_Concept_Diagram_v8_tree_only.png'),
("A4","Short Section B v2 (deck: old v15)",R+'13_perspective_sections/Short_Section_B_preview_v2.jpg'),
("B1","Tree-building concept v14",P+'concept/Tree_Building_Concept_Diagram_v14.png'),
("B2","Exploded program axon v1",R+'03_massing_and_structure/Hostel_Axon_Exploded_Program_v1.png'),
("B3","Massing diagram labeled v5",R+'03_massing_and_structure/MASSING_DIAGRAM_labeled_v5.png'),
("B4","Exploded axon SE v1",R+'03_massing_and_structure/Hostel_Axo_Exploded_SE_v1.jpg'),
("B5","Tree units plans + sections v2.1",R+'03_massing_and_structure/Tree_Units_Plans_Sections_v2.1.png'),
("B6","Bridges in ruin axon v1",R+'07_substructure_bridges/F2_to_F5_Bridges_in_ruin_axon_v1.png'),
("B7","Bridges simple axon SE v1",R+'07_substructure_bridges/F2_to_F5_Bridges_simple_axon_SE_v1.png'),
("B8","Polycarbonate wave view v9",R+'06_facades_and_materials/Poly_wave_cindiview_v9.jpg'),
("B9","Unit window boxes v9",R+'06_facades_and_materials/Unit_Window_Boxes_All_Three_Corner_v9.jpg'),
("B10","Roofs aerial v1",R+'06_facades_and_materials/Roofs_aerial_enchanted_v1.jpg'),
("B11","Roofs from bridge v1",R+'06_facades_and_materials/Roofs_bridge_enchanted_v1.jpg'),
("B12","8-bed metal x unit colours v1",R+'06_facades_and_materials/8Bed_Metal_x_Unit_Colours_v1.png'),
("B13","Lobby exterior v10",R+'08_F1_lobby/Lobby_Exterior_v10.png'),
("B14","Lobby glass detail sheet v10",R+'08_F1_lobby/Glass_Detail_Sheet_v10.png'),
("B15","Lobby views v7",R+'08_F1_lobby/F1_Lobby_Views_v7.png'),
("B16","Site model assembled v12",R+'09_physical_site_model/Site_Model_Assembled_v12.png'),
("B17","Site model exploded axon v12",R+'09_physical_site_model/Site_Model_Exploded_Axon_v12.png'),
("B18","Section cuts by level v1",P+'sections/Section_Cuts_By_Level_v1.png'),
("B19","People in plan, contact sheet v2",P+'plan_people/Plan_Figures_Contact_Sheet_v2.png'),
("B20","People in elevation, contact sheet v2",P+'plan_people/Elevation_Figures_Contact_Sheet_v2.png'),
]
W,H=560,362; cols=4; lab=44; pad=16
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',22); f2=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
rows=(len(items)+cols-1)//cols
S=Image.new('RGB',(cols*(W+pad)+pad,rows*(H+lab+pad)+pad+60),'white'); d=ImageDraw.Draw(S)
d.text((pad,18),"A = newer version of a slide already in the deck     B = not in the deck yet",font=f,fill=(30,30,30))
for i,(k,t,p) in enumerate(items):
    im=Image.open(p).convert('RGB'); im.thumbnail((W,H),Image.LANCZOS)
    r,c=divmod(i,cols); x=pad+c*(W+pad); y=60+pad+r*(H+lab+pad)
    col=(30,90,200) if k[0]=='A' else (190,110,20)
    d.text((x,y),k,font=f,fill=col); d.text((x+(52 if len(k)>2 else 40),y+4),t,font=f2,fill=(40,40,40))
    d.rectangle([x-1,y+lab-12,x+W,y+lab-12+H],outline=col,width=2)
    S.paste(im,(x+(W-im.width)//2,y+lab-12+(H-im.height)//2))
S.save(sys.argv[1],quality=88); print(S.size)
