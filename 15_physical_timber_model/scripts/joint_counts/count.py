import pickle, collections
cols,beams=pickle.load(open('cb.pkl','rb'))
X=[-81.5,-51.5,-31.5,-11.5,8.5,28.5,48.5,78.5];Y=[-11.45,9.55,30.55,49.55,68.55,87.55]
def snap(v,G):
    g=min(G,key=lambda a:abs(a-v)); assert abs(g-v)<2.1,(v,g); return g
arms=collections.defaultdict(set)
for b in cols:
    x=snap((b[0]+b[3])/2,X);y=snap((b[1]+b[4])/2,Y);z0=round(b[2]);z1=round(b[5])
    arms[(x,y,z0)].add('up');arms[(x,y,z1)].add('dn')
bad=[]
for d,b in beams:
    z=round(b[5])
    if d=='x':
        y=snap((b[1]+b[4])/2,Y);x0=snap(b[0]-0.5,X);x1=snap(b[3]+0.5,X)
        arms[(x0,y,z)].add('+x');arms[(x1,y,z)].add('-x')
    else:
        x=snap((b[0]+b[3])/2,X);y0=snap(b[1]-0.5,Y);y1=snap(b[4]+0.5,Y)
        arms[(x,y0,z)].add('+y');arms[(x,y1,z)].add('-y')
pickle.dump(dict(arms),open('arms.pkl','wb'))
# nodes where beam arrives w/o column
nocol=[k for k,a in arms.items() if not ({'up','dn'}&a)]
print('beam-only nodes',nocol)
c=collections.Counter()
for k,a in arms.items():
    n=len(a); hb=len([s for s in a if 'x' in s or 'y' in s])
    c[(k[2],n)]+=1
for k in sorted(c): print(k,c[k])
tot=collections.Counter(len(a) for a in arms.values()); print(tot, sum(tot.values()))
