import pickle, collections
arms=pickle.load(open('arms.pkl','rb'))
def shape(a):
    h=[s for s in a if s[1] in 'xy']
    v=''.join(s for s in ['dn','up'] if s in a)
    hx=sum(1 for s in h if 'x' in s); hy=len(h)-hx
    if len(h)==1: hs='1 beam'
    elif len(h)==2: hs='2 beams straight' if hx in (0,2) else '2 beams corner'
    elif len(h)==3: hs='3 beams T'
    elif len(h)==4: hs='4 beams cross'
    else: hs='no beams'
    return (len(a), v, hs)
c=collections.Counter(); lv=collections.defaultdict(collections.Counter)
for k,a in arms.items():
    s=shape(a); c[s]+=1; lv[s][k[2]]+=1
for s in sorted(c): print(s,c[s],dict(lv[s]))
