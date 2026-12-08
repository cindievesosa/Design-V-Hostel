import pickle, collections, csv
cols,beams=pickle.load(open('cb.pkl','rb')); arms=pickle.load(open('arms.pkl','rb'))
X=[-81.5,-51.5,-31.5,-11.5,8.5,28.5,48.5,78.5];Y=[-11.45,9.55,30.55,49.55,68.55,87.55]
snap=lambda v,G:min(G,key=lambda a:abs(a-v))
MM=3.175; SOCK=2.7375
rows=collections.Counter()
for b in cols:
    z0=round(b[2]); fl={0:'Floor 1 (+0 to +12)',12:'Floor 2 (+12 to +24)',24:'Floor 3 (+24 to +36)',36:'Floor 4 (+36 to +48)'}[z0]
    L= (11.5*MM-SOCK) if z0==0 else 12*MM-2*SOCK
    rows[(fl,'Columns',round(L,2))]+=1
for d,b in beams:
    z=round(b[5]); lv=f'Beams at +{z}'
    if d=='x': a=snap(b[0]-0.5,X); c=snap(b[3]+0.5,X)
    else: a=snap(b[1]-0.5,Y); c=snap(b[4]+0.5,Y)
    span=round(c-a,2); L=span*MM-2*SOCK
    rows[(lv,f'Beams {"E-W" if d=="x" else "N-S"} ({span:g} ft bay)',round(L,2))]+=1
order=lambda k:(k[0][0].startswith('Beams'),k[0][0],k[0][1],k[0][2])
w=csv.writer(open('Stick_Cut_List_1-8in_v1.csv','w',newline=''))
w.writerow(['Group','Member','Qty','Length mm','Length in'])
tot=collections.Counter()
for k,n in sorted(rows.items(),key=order):
    w.writerow([k[0],k[1],n,f'{k[2]:.2f}',f'{k[2]/25.4:.3f}']); print(k[0],'|',k[1],'| x',n,'|',f'{k[2]:.2f} mm',f'{k[2]/25.4:.3f} in'); tot[k[2]]+=n
print('--- by length'); 
for L,n in sorted(tot.items()): print(n,'x',L,'mm',round(L/25.4,3),'in')
print(sum(tot.values()))
