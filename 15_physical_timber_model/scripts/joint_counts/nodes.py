import pickle, collections
d=pickle.load(open('struct.pkl','rb'))
cols=[];beams=[];other=[]
for l,t,n,b in d:
    if 'grid' in l: continue
    dx,dy,dz=b[3]-b[0],b[4]-b[1],b[5]-b[2]
    if dz>2: cols.append(b)
    elif dx>dy: beams.append(('x',b))
    else: beams.append(('y',b))
print(len(cols),len(beams))
print('col z ranges',collections.Counter((round(b[2],2),round(b[5],2)) for b in cols))
print('col x',sorted(set(round((b[0]+b[3])/2,2) for b in cols)))
print('col y',sorted(set(round((b[1]+b[4])/2,2) for b in cols)))
print('beam z',collections.Counter((round(b[2],2),round(b[5],2)) for _,b in beams))
print('beam sizes',collections.Counter((round(b[3]-b[0],2),round(b[4]-b[1],2),round(b[5]-b[2],2)) for _,b in beams))
pickle.dump((cols,beams),open('cb.pkl','wb'))
