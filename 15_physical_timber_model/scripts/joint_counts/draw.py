import pickle, collections, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from jtypes_fn import shape
arms=pickle.load(open('arms.pkl','rb'))
cols,beams=pickle.load(open('cb.pkl','rb'))
IDS={(1,'up','no beams'):('JNT-01','1-way','Base foot (column on ground)'),
(3,'dn','2 beams corner'):('JNT-02','3-way','Top corner: column + 2 beams at 90°'),
(4,'dn','3 beams T'):('JNT-03','4-way','Top T: column + 3 beams'),
(4,'dnup','2 beams corner'):('JNT-04','4-way','Mid corner: column through + 2 beams at 90°'),
(4,'dnup','2 beams straight'):('JNT-05','4-way','Mid straight: column through + 2 beams in line'),
(5,'dn','4 beams cross'):('JNT-06','5-way','Top cross: column + 4 beams'),
(5,'dnup','3 beams T'):('JNT-07','5-way','Mid T: column through + 3 beams'),
(6,'dnup','4 beams cross'):('JNT-08','6-way','Mid cross: column through + 4 beams')}
COL={'JNT-01':'#8a8f86','JNT-02':'#d8bdb7','JNT-03':'#b98c86','JNT-04':'#c9d1dc','JNT-05':'#8e9da7','JNT-06':'#e3c98f','JNT-07':'#969b76','JNT-08':'#5f6b52'}
X=[-81.5,-51.5,-31.5,-11.5,8.5,28.5,48.5,78.5];Y=[-11.45,9.55,30.55,49.55,68.55,87.55]
node={k:IDS[shape(a)][0] for k,a in arms.items()}
cnt=collections.Counter(node.values())
lv=collections.defaultdict(collections.Counter)
for k,i in node.items(): lv[i][k[2]]+=1
import json; json.dump({i:{'total':cnt[i],'by_level':{f'+{z}':n for z,n in sorted(lv[i].items())}} for i in sorted(cnt)},open('counts.json','w'),indent=1)
fig=plt.figure(figsize=(17,11),dpi=150); fig.patch.set_facecolor('#f7f4ee')
fig.text(0.03,0.955,'Mass timber model joints: where each ID goes',fontsize=22,fontname='DejaVu Sans',weight='bold',color='#333')
fig.text(0.03,0.925,'From Hostel_Whole_Building_v9 (151 columns, 222 beams, 194 joints). Plans of each level, columns numbered 1-8, rows A-F.',fontsize=11,color='#555')
levels=[0,12,24,36,48]; names={0:'Ground +0 (bases)',12:'+12',24:'+24',36:'+36',48:'+48 (top)'}
pos=[(0.03,0.50),(0.36,0.50),(0.69,0.50),(0.03,0.08),(0.36,0.08)]
for z,(px,py) in zip(levels,pos):
    ax=fig.add_axes([px,py,0.30,0.38]); ax.set_aspect('equal'); ax.axis('off')
    for d,b in beams:
        if round(b[5])!=z: continue
        if d=='x': yy=(b[1]+b[4])/2; ax.plot([b[0]-.5,b[3]+.5],[yy,yy],color='#b39b7a',lw=3,zorder=1,solid_capstyle='butt')
        else: xx=(b[0]+b[3])/2; ax.plot([xx,xx],[b[1]-.5,b[4]+.5],color='#b39b7a',lw=3,zorder=1,solid_capstyle='butt')
    for i,x in enumerate(X): ax.text(x,Y[-1]+9,str(i+1),ha='center',fontsize=8,color='#777')
    for j,y in enumerate(Y): ax.text(X[0]-9,y,'ABCDEF'[j],va='center',ha='center',fontsize=8,color='#777')
    for k,i in node.items():
        if k[2]!=z: continue
        ax.scatter(k[0],k[1],s=330,c=COL[i],edgecolors='#333',linewidths=.6,zorder=3)
        ax.text(k[0],k[1],i[-1],ha='center',va='center',fontsize=7.5,weight='bold',color='#fff' if i in('JNT-01','JNT-05','JNT-07','JNT-08','JNT-03') else '#222',zorder=4)
    ax.set_xlim(X[0]-13,X[-1]+5); ax.set_ylim(Y[0]-6,Y[-1]+13)
    s=', '.join(f'{i[-2:]}×{lv[i][z]}' for i in sorted(lv) if lv[i][z])
    ax.set_title(f'Level {names[z]}   ({sum(1 for k in node if k[2]==z)} joints)',fontsize=12,loc='left',color='#333')
# legend table with icons
lx=0.69
fig.text(lx,0.43,'Joint IDs (number in the dot = last digit of the ID)',fontsize=12,weight='bold',color='#333')
for n,(key,(i,w,desc)) in enumerate(sorted(IDS.items(),key=lambda t:t[1][0])):
    y=0.385-n*0.045
    fig.patches.append(matplotlib.patches.Circle((lx+0.01,y+0.007),0.008,transform=fig.transFigure,facecolor=COL[i],edgecolor='#333',lw=.6))
    fig.text(lx+0.025,y,f'{i}  {w}',fontsize=11,weight='bold',color='#333')
    fig.text(lx+0.105,y,desc,fontsize=8.5,color='#444')
    fig.text(0.985,y,f'× {cnt[i]}',fontsize=12,weight='bold',ha='right',color='#333')
fig.text(lx+0.025,0.385-8*0.045+0.005,f'TOTAL  {sum(cnt.values())} joints',fontsize=12,weight='bold',color='#333')
fig.savefig('Timber_Joints_Plan_v1.png',facecolor=fig.get_facecolor()); print(cnt)
