# builds /mnt/project-files/DV_organized/DV = current deliverables sorted by kind (latest version only)
import os,re,shutil,glob
PF='/mnt/project-files/'; OUT=PF+'DV_organized/DV/'
C=PF+'final/cur/'
def latest(paths):
    best={}
    for p in paths:
        b=os.path.basename(p); m=re.match(r'(.*)_v(\d+)(\.\w+)$',b)
        k=(m.group(1)+m.group(3)) if m else b; v=int(m.group(2)) if m else 0
        if k not in best or v>best[k][0]: best[k]=(v,p)
    return [p for v,p in best.values()]
def cur(*pats): return latest([p for pat in pats for p in glob.glob(C+pat)])
M={
 '01_Floor_Plans':[PF+f'floor_plans_v1/Floor_{i}_Plan_v76.png' for i in range(1,6)]+[PF+'floor_plans_v1/cut_heights/Plan_Cut_Heights_3D_v1.png'],
 '02_Sections':cur('Hostel_Section_*'),
 '03_Site':cur('Site_Plan*','Tree_Density_Diagram_full.jpg','Site_Model_Assembled*'),
 '04_Renders/Exterior':latest(glob.glob(PF+'final/renders_v2/Exterior_*')+glob.glob(PF+'final/renders_v2/Cover_Hero_Midterm_Style_*'))+cur('Arrival_*','Hostel_Hero_Closeup*','Lobby_Exterior*'),
 '04_Renders/Interior':cur('8Bed_Interior*','ADA_Interior*','Cafe_View*','Indoor_Garden*','F1_Lobby_Views*','Lobby_Cutaway*','8Bed_Axon*','ADA_Cutaway*'),
 '04_Renders/Massing_Story':latest(glob.glob(PF+'final/renders_v2/Massing_Step_*')),
 '05_Diagrams':cur('Hostel_Bubble*','Hostel_Program_Matrix*','MASSING_DIAGRAM*','Hostel_Axo_Exploded*','F2_to_F5_Bridges*','Whole_Building_*'),
 '06_Rooms_and_Units':cur('8Bed_Plan*','ADA_Room_Plan*','Cafe_Plan*'),
 '07_Rhino_Models':[PF+'whole_building_v1/Hostel_Whole_Building_v9.3dm',PF+'unit_print_v1/Unit_Types_Print_1-8in_v11.3dm',PF+'laser_bridges_v1/Bridges_Laser_Cut_Clean_v1.3dm',PF+'Shower_Rooms_Glow_v2.3dm'],
 '08_Physical_Model':[PF+'unit_print_v1/Unit_Types_Print_Preview_v11.png',PF+'unit_print_v1/Glass_Cut_List_v11.txt',PF+'laser_bridges_v1/Bridges_Laser_Cut_Clean_v1.png'],
 '09_Presentation':[PF+'final/Final_Template_11x17_v45.pptx',PF+'final/Final_Template_11x17_v45.pdf',PF+'final/palette/Presentation_Palette_from_Cindi.png'],
 '10_Furniture/Taxonomy':glob.glob(PF+'furniture_v1/taxonomy/*.xlsx')+glob.glob(PF+'furniture_v1/taxonomy/*.csv'),
 '10_Furniture/Layout_Editor':[PF+'furniture_v1/Furniture_Layout_Editor_v1.html'],
}
if os.path.isdir(OUT): shutil.rmtree(OUT)
tot=0; lines=[]
for d,fs in M.items():
    os.makedirs(OUT+d,exist_ok=True); lines.append(f'\n{d}/')
    for f in sorted(fs):
        if not os.path.exists(f): print('MISSING',f); continue
        shutil.copy2(f,OUT+d+'/'); s=os.path.getsize(f); tot+=s
        lines.append(f'  {os.path.basename(f)}  ({s/1e6:.1f} MB)')
open(OUT+'00_README.txt','w').write('''DESIGN V HOSTEL - Smallpox Hospital adaptive re-use (ARCH 3512)
Current deliverables only, newest version of each. Built %s.

Not copied (too large for this folder, kept in the project files / GitHub):
  Design V Site Model_pines_2.1_v12.3dm (333 MB, full site with pines, Manhattan/Queens)
  Older versions of every plan, render and model.

Furniture: 10_Furniture/Taxonomy has every furniture type with a code (BED-01, SEA-03 ...),
counts per floor, typical size and a column to mark which ones get a detailed 3D model.
10_Furniture/Layout_Editor/Furniture_Layout_Editor_v1.html opens in any browser (works offline):
move, rotate, mirror, add, remove furniture on each floor, then Export layout (JSON) or Save floor SVG.
'''%__import__('datetime').date.today()+'\n'.join(lines)+f'\n\nTotal {tot/1e6:.0f} MB\n')
print(f'{tot/1e6:.0f} MB'); print('\n'.join(lines))
