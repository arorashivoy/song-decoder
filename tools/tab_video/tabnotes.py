# Give each note a time from the cursor, and find slides, hammer-ons and vibrato. Usage: tabnotes.py dir
import json,sys,numpy as np,cv2
sys.argv=[sys.argv[0]]+sys.argv[1:]
import tabocr as T,os
ARC=int(os.environ.get('ARC','21'))
D=T.D;P=T.P;O=json.load(open(D+'ocr.json'))
out=[];barl=[]
for i,p in enumerate(P):
    o=O[str(i)];im=T.dark(i)
    for g in ((0,) if not o['split'] else (0,1)):
        x0,x1=(0,1920) if not o['split'] else ((0,905),(905,1920))[g];y0,dy=T.FULL if not o['split'] else T.SPLIT
        c=[q for q in p['cur'] if x0<=q[1]<x1]
        # keep the longest rising run
        run=[];best=[]
        for q in c:
            if run and not(0<=q[1]-run[-1][1]<60 and q[0]-run[-1][0]<.4):
                best=max(best,run,key=len);run=[]
            run.append(q)
        best=max(best,run,key=len)
        if len(best)<6:continue
        if best[-1][1]-best[0][1]<60:continue
        ct=np.array([q[0] for q in best]);cx=np.array([q[1] for q in best])
        v0=np.polyfit(ct[:12],cx[:12],1)[0];v1=np.polyfit(ct[-12:],cx[-12:],1)[0]
        def tm(x):
            if x<cx[0]:return ct[0]-(cx[0]-x)/max(v0,40)
            if x>cx[-1]:return ct[-1]+(x-cx[-1])/max(v1,40)
            return float(np.interp(x,cx,ct))
        N=[]
        z=im[int(round(y0))+3:int(round(y0+5*dy))-3,x0:x1]>95;v=np.where(z.all(0))[0]
        for q in (np.split(v,np.where(np.diff(v)>14)[0]+1) if len(v) else []):
            xx=float(q.mean())+x0
            if cx[0]-60<xx<cx[-1]+60:barl.append((round(tm(xx),3),i,g))
        for n in o['notes']:
            if n['g']!=g:continue
            t=n['t'];pad=t.startswith('(') or t.endswith(')');core=t.strip('()')
            if not core or (n['r']<(.75 if core=='1' else .8) and len(core)==1) or (n['small'] and core in('1','X')) or (len(core)==2 and core[0]!='1'):continue
            x=(n['x0']+n['x1'])/2
            if t.startswith('(') and not t.endswith(')'):x+=4
            if t.endswith(')') and not t.startswith('('):x-=4
            N.append(dict(x=x,s=n['s'],f=core,tie=pad,small=n['small'],fix=n.get('fix',0),r=n['r'],w=len(core)))
        N.sort(key=lambda n:(-len(n['f']),-n['r']));K=[]
        for n in N:
            if all(m['s']!=n['s'] or abs(m['x']-n['x'])>(16 if len(m['f'])>len(n['f']) and n['f']!='X' else 9) for m in K):K.append(n)
        N=K
        N.sort(key=lambda n:(n['x'],n['s']))
        # waves
        b=(im[int(y0)-70:int(y0)-9]>90).astype(np.uint8);b=cv2.dilate(b,np.ones((3,7),np.uint8));k,l,st,_=cv2.connectedComponentsWithStats(b)
        waves=[(s[0]+3,s[0]+s[2]-3) for s in st[1:] if s[2]>40 and s[3]<20 and s[4]>.45*s[2]*s[3]]
        for n in N:
            same=[m for m in N if m['s']==n['s'] and 8<m['x']-n['x']<130]
            n['vib']=any(abs(w[0]-n['x'])<14 for w in waves)
            n['next']=None
            col=[m['s'] for m in N if abs(m['x']-n['x'])<9]
            if same:
                m=same[0];a=int(n['x']+7*n['w']*(1 if not n['small'] else .75)+2+(7 if n['tie'] else 0));e=int(m['x']-7*m['w']*(1 if not m['small'] else .75)-2-(7 if m['tie'] else 0))
                y=y0+dy*(n['s']-1);kind=''
                if e-a>3:
                    reg=im[int(y)-8:int(y)+10,a:e]>90;reg=reg.copy();ly=int(round(y))-int(y)+8;reg[ly-1:ly+2]=0
                    # ignore arcs: only rows near the line
                    yy,xx=np.where(reg)
                    if len(yy)>12:
                        r=np.corrcoef(xx,yy)[0,1]
                        if abs(r)>.75 and yy.max()-yy.min()>8:kind='/' if r<0 else '\\'
                if not kind:
                    Q=[im[:,max(0,q-2):q+3].max(1)>110 for q in (int(n['x']+.38*(m['x']-n['x'])),int(n['x']+.62*(m['x']-n['x'])))]
                    for s,sg in((min(col),-1),(max(col),1),(n['s'],-1),(n['s'],1)):
                        yy=y0+dy*(s-1);r=[q for q in (int(round(yy+sg*d)) for d in range(6,ARC)) if min(abs(q-y0-dy*k) for k in range(6))>2.5]
                        if all(C[r].any() and C[r].sum()<=7 and not C[[int(round(yy+sg*d)) for d in range(ARC,ARC+5)]].all() for C in Q) and not any((im[int(y0)+8:int(y0+4*dy),q]>110).sum()>28 for q in range(int(n['x'])+12,int(m['x'])-12)):kind='arc';break
                n['next']=(m['f'],kind,m['tie'])
        for n in N:out.append(dict(n,t=round(tm(n['x']),3),pg=i,g=g,on=bool(cx[0]-12<=n['x']<=cx[-1]+12)))
# join pages: prefer the page where the cursor passed the note
out.sort(key=lambda n:(n['g'],n['t']));res=[]
for n in sorted(out,key=lambda n:not n['on']):
    i=n['pg'];before=i>0 and P[i]['a']-P[i-1]['b']<.15;after=i+1<len(P) and P[i+1]['a']-P[i]['b']<.15
    if not n['on'] and ((n['t']<P[i]['a'] and before) or (n['t']>P[i]['b'] and after)):continue
    if not n['on'] and not(-.45<n['t']-P[i]['a']<.3 or -.3<n['t']-P[i]['b']<.45):continue
    if any(m['g']==n['g'] and m['s']==n['s'] and m['pg']!=n['pg'] and abs(m['t']-n['t'])<(.17 if m['f']==n['f'] and not n['on'] else .06) for m in res):continue
    res.append(n)
res.sort(key=lambda n:(n['t'],n['s']));json.dump(res,open(D+'notes.json','w'));json.dump(sorted(barl),open(D+'barlines.json','w'))
print(len(res),'low score:',[(n['t'],n['s'],n['f'],n['r']) for n in res if n['r']<.83][:40])
