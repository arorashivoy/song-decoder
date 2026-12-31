# Read notes from clean tab pages. Usage: tabocr.py dir  -> dir/notes.json
import cv2,json,numpy as np,sys
D=sys.argv[1]+'/';P=json.load(open(D+'pages.json'))
import os;TD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'digits','')
def dark(i):return 255-cv2.imread(D+f'pages/{i:02d}.png').max(2)
import os
FULL=(float(os.environ.get('Y0','118.2')),26.35);SPLIT=(119.8,24.57)
T={k:cv2.imread(TD+k+'.png',0) for k in '0123456789X('}
T[')']=cv2.flip(T['('],1)
def tpl(sc):return{k:cv2.resize(v,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA) for k,v in T.items()}
def scan(im,y0,dy,sc,x0,x1,small):
    out=[];t=tpl(sc)
    for s in range(6):
        y=y0+s*dy;hits=[]
        for k,m in t.items():
            h,w=m.shape;a=int(round(y-h/2))-2;reg=im[a:a+h+4,x0:x1]
            if reg.shape[0]<h:continue
            r=cv2.matchTemplate(reg,m,cv2.TM_CCOEFF_NORMED).max(0)
            for x in np.where(r>(.66 if not small and k in '124' else .8 if not small else .76))[0]:
                if k=='1':
                    q=im[:,x+x0:x+x0+w].max(1)>110;c=int(y)
                    if q[c-int(h/2)-2:c-int(h/2)+1].all() or q[c+int(h/2):c+int(h/2)+3].all():continue
                hits.append((float(r[x]),x+x0+w/2,k,w))
        hits.sort(reverse=True);keep=[]
        for h in hits:
            if all(abs(h[1]-q[1])>.62*min(h[3],q[3])+ .2*max(h[3],q[3]) for q in keep):keep.append(h)
        out+=[(s+1,q[1],q[2],round(q[0],2),q[3]) for q in keep]
    return out
def group(sy,gap):
    sy.sort(key=lambda q:(q[0],q[1]));N=[]
    for s,x,k,r,w in sy:
        if N and N[-1]['s']==s and x-N[-1]['x1']<gap and N[-1]['t'][-1]!=')' and not(k=='(' and N[-1]['t']) and not(k!=')' and len(N[-1]['t'].strip('('))>1):N[-1]['t']+=k;N[-1]['x1']=x;N[-1]['r']=min(N[-1]['r'],r)
        else:N.append(dict(s=s,x0=x,x1=x,t=k,r=r))
    return N
def page(i):
    im=dark(i);a=cv2.imread(D+f'pages/{i:02d}.png')
    split=(im[int(round(FULL[0]))-1:int(round(FULL[0]))+2].max(0)>90).mean()<.5 and not os.environ.get("NOSPLIT")
    parts=[(0,1920,FULL,1.)] if not split else [(0,900,SPLIT,.932),(912,1920,SPLIT,.932)]
    res=[]
    for n,(x0,x1,(y0,dy),sc) in enumerate(parts):
        big=scan(im,y0,dy,sc,x0,x1,False);sm=scan(im,y0,dy,sc*.735,x0,x1,True)
        sm=[q for q in sm if all(q[0]!=b[0] or abs(q[1]-b[1])>13 or b[3]<q[3]-.04 for b in big)]
        big=[b for b in big if all(q[0]!=b[0] or abs(q[1]-b[1])>13 for q in sm)]
        for q in group(big,18*sc):
            c=q['t'].strip('()')
            if len(c)==1 and c!='X' and '(' not in q['t'] and ')' not in q['t']:
                # An arc can hide the other digit of a two-digit number, so look for it with a lower limit.
                y=y0+(q['s']-1)*dy;t=tpl(sc);x=q['x0'] if q['t'][0]!='(' else q['x1']
                def at(k,xc):
                    h,w=t[k].shape;a=int(round(y-h/2))-2;l=int(round(xc-w/2))-3
                    if l<x0 or l+w+6>x1:return 0
                    return float(cv2.matchTemplate(im[a:a+h+4,l:l+w+6],t[k],cv2.TM_CCOEFF_NORMED).max())
                if c=='1':
                    k=max('0123456789',key=lambda k:at(k,x+14.6*sc));v=at(k,x+14.6*sc)
                    if v>.6:q=dict(q,t=q['t'].replace(c,'1'+k),x1=x+14.6*sc,r=v,fix=1)
                elif at('1',x-13.5*sc)>.6:q=dict(q,t=q['t'].replace(c,'1'+c),x0=x-13.5*sc,r=at('1',x-13.5*sc),fix=1)
            res.append(dict(q,g=n,small=0))
        for q in group(sm,14*sc):res.append(dict(q,g=n,small=1))
    return split,res
if __name__=='__main__':
    al={}
    for i in range(len(P)):
        sp,r=page(i);al[i]=dict(split=bool(sp),notes=r)
    json.dump(al,open(D+'ocr.json','w'),default=float)
    for i in list(al)[:6]:
        print(i,al[i]['split'],[(n['s'],round(n['x0']),n['t'],n['small'],n['r']) for n in sorted(al[i]['notes'],key=lambda n:n['x0'])])
