import json,sys
D=sys.argv[1];P=json.load(open(D+'/gz.json'));R=[]
for k,p in enumerate(P):
    ev=[];cur=[]
    for t,l,x,s in p['cur']:
        if cur and (l!=cur[-1][1] or abs(x-cur[-1][2])>7):ev.append(cur);cur=[]
        cur.append((t,l,x))
    if cur:ev.append(cur)
    ev=[e for e in ev if len(e)>=1]
    R.append([(e[0][0],e[0][1],sorted(z[2] for z in e)[len(e)//2],len(e)) for e in ev])
json.dump(R,open(D+'/stops.json','w'))
for k in map(int,sys.argv[2:]):print(k,[(t,l,round(x),n) for t,l,x,n in R[k]])
