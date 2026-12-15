# Split each Studio Alternativi .ai sheet into one vector file per figure (PDF + SVG), sorted into plan/ and elevation/.
# Figures are re-drawn at 1:50 (1 m = 2 cm) so every pack shares one scale.
import pymupdf, json, os, sys, csv
import numpy as np
from scipy import ndimage
OUT=sys.argv[1]
SHEETS={ # file, pack code, page units per metre (from standing elevation figures ~1.72 m, or desk/laptop for the school set), plan ids, names
 'mixed':('/tmp/sa/CAD_Vector_Mixed_People_Set_SA/CAD_Vector_Mixed_People_Set_SA.ai','SA-MixedSet',110,
   {12:'group_of_six_sitting_in_circle',13:'walking_on_phone',14:'walking_with_backpack',15:'sitting_reading_on_bag',16:'lying_with_hat',
    17:'two_people_passing',18:'group_dining_at_table',19:'two_people_laptops_round_table',20:'four_people_sitting_talking',21:'walking_with_bag'}),
 'pack01':('/tmp/sa/SA_CAD_LAB_STUDIO_PPL01/CAD LAB STUDIO/SA_Vector_People.ai','SA-Pack01',124,
   {12:'lying_arms_spread',13:'reaching_out',14:'walking_with_backpack',15:'standing_with_stick',16:'lying_on_side',17:'lying_curly_hair'}),
 'pack02':('/tmp/sa/SA_CADLABSTUDIO_PPL02/SA_CAD Lab Studio_Pack 02.ai','SA-Pack02',130,
   {7:'sitting_legs_up',8:'running',9:'carrying_crate',10:'on_beanbag',11:'two_kids_playing',12:'holding_mug',13:'cat',14:'pointing'}),
 'peoplemix':('/tmp/sa/SA_CLS_People_Mix/CAD File People Mix.ai','SA-PeopleMix',120,
   {6:'two_people_board_game_on_floor',7:'two_people_laptops_round_table',8:'standing_on_phone',9:'reaching',10:'carrying_basket',
    11:'sitting_with_snack',12:'sitting_with_cup',13:'sitting_on_floor_reading',14:'sitting_cross_legged',15:'holding_phone',16:'standing'}),
 'school':('/tmp/sa/CAD_Vector_School_Students_and_Kindergarten_Sitting_Top_View_SA/CAD_Vector_School_Students_and_Kindergarten_Sitting_Top_View_SA.ai','SA-School',420,
   {0:'two_students_desk_crafts',1:'two_students_desk_writing',2:'student_desk_calculator',3:'two_students_desk_laptops',4:'student_chair_desk_a',
    5:'student_chair_desk_b',6:'student_laptop',7:'student_desk_drawing',8:'student_bench_tablet'}),
}
CM_PER_M=2.0           # 1:50
PT_PER_CM=72/2.54
rows=[]
for key,(f,code,upm,plans) in SHEETS.items():
    doc=pymupdf.open(f); pg=doc[0]
    sc=2000/pg.rect.width
    pix=pg.get_pixmap(matrix=pymupdf.Matrix(sc,sc),colorspace=pymupdf.csGRAY)
    a=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.h,pix.w)
    dil=ndimage.binary_fill_holes(ndimage.binary_dilation(a<200,iterations=8))
    lab,n=ndimage.label(dil)
    objs=ndimage.find_objects(lab)
    keep=[i+1 for i,s in enumerate(objs) if (s[0].stop-s[0].start)*(s[1].stop-s[1].start)>=400]
    idx={lab_id:k for k,lab_id in enumerate(keep)}     # same numbering as seg.py
    groups={k:[] for k in range(len(keep))}
    for d in pg.get_drawings():
        it=d['items'][0]; p=it[1] if it[0]!='re' else it[1].tl
        if it[0]=='qu': p=it[1].ul
        x=min(max(int(p.x*sc),0),pix.w-1); y=min(max(int(p.y*sc),0),pix.h-1)
        l=lab[y,x]
        if l==0:  # nearest label in a small window
            w=lab[max(0,y-6):y+7,max(0,x-6):x+7]; nz=w[w>0]; l=nz[0] if nz.size else 0
        if l in idx: groups[idx[l]].append(d)
    k_scale=CM_PER_M*PT_PER_CM/upm   # page units -> pt at 1:50
    for k,ds in groups.items():
        if not ds: continue
        r=pymupdf.Rect(ds[0]['rect'])
        for d in ds: r|=d['rect']
        r=pymupdf.Rect(r.x0-2,r.y0-2,r.x1+2,r.y1+2)
        kind='plan' if k in plans else 'elevation'
        name=f"{code}_{kind}_{k:02d}" + (f"_{plans[k]}" if k in plans else '')
        out=pymupdf.open(); W=r.width*k_scale; H=r.height*k_scale
        np_=out.new_page(width=W,height=H)
        T=lambda q:pymupdf.Point((q.x-r.x0)*k_scale,(q.y-r.y0)*k_scale)
        for d in ds:
            sh=np_.new_shape()
            for it in d['items']:
                if it[0]=='l': sh.draw_line(T(it[1]),T(it[2]))
                elif it[0]=='c': sh.draw_bezier(T(it[1]),T(it[2]),T(it[3]),T(it[4]))
                elif it[0]=='re': rr=it[1]; sh.draw_rect(pymupdf.Rect(T(rr.tl),T(rr.br)))
                elif it[0]=='qu': q=it[1]; sh.draw_quad(pymupdf.Quad(T(q.ul),T(q.ur),T(q.ll),T(q.lr)))
            sh.finish(color=d.get('color'),fill=d.get('fill'),width=(d.get('width') or 0.5)*k_scale,
                      closePath=d.get('closePath',False),even_odd=d.get('even_odd',False),
                      lineCap=max(d.get('lineCap') or [0]) if isinstance(d.get('lineCap'),(list,tuple)) else (d.get('lineCap') or 0),
                      lineJoin=d.get('lineJoin') or 0)
            sh.commit()
        sub=os.path.join(OUT,kind,code); os.makedirs(sub,exist_ok=True)
        out.save(os.path.join(sub,name+'.pdf'))
        open(os.path.join(sub,name+'.svg'),'w').write(out[0].get_svg_image(text_as_path=True))
        rows.append([kind,code,name,round(r.width/upm,2),round(r.height/upm,2)])
    print(key,len(keep),'figures')
with open(os.path.join(OUT,'figure_index.csv'),'w',newline='') as fh:
    w=csv.writer(fh); w.writerow(['type','pack','file','width_m','depth_or_height_m']); w.writerows(rows)
