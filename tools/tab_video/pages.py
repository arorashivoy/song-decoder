# Save one clean picture for each page of a tab with a moving cursor. Usage: pages.py video outdir y0 height fps
import subprocess,sys,numpy as np,json,os
from PIL import Image
v,out,y0,H,F=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]);W=1920
os.makedirs(out+'/pages',exist_ok=True)
p=subprocess.Popen(['ffmpeg','-v','error','-i',v,'-vf',f'fps={F},crop={W}:{H}:0:{y0}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
prev=None;k=0;pages=[];cur=None
def close():
    global cur
    if cur and len(cur['f'])>=8:
        im=np.median(np.stack(cur['f'][::max(1,len(cur['f'])//25)]),0).astype(np.uint8);n=len(pages)
        Image.fromarray(im).save(f'{out}/pages/{n:02d}.png');pages.append(dict(a=cur['a'],b=cur['b'],cur=cur['c']))
    cur=None
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3);t=round(k/F,3);k+=1
    dark=(a.max(2)<110)
    s=a.astype(np.int16);q=np.median(s[5:85],0);c=np.where(q[:,2]-q[:,0]>11)[0];cx=[float(q.mean()) for q in np.split(c,np.where(np.diff(c)>4)[0]+1)] if len(c) else []
    same=prev is not None and (dark^prev).mean()<.0025
    if not same:close();cur=dict(a=t,f=[],c=[])
    if cur is None:cur=dict(a=t,f=[],c=[])
    cur['f'].append(a);cur['b']=t
    cur['c']+=[(t,round(q,1)) for q in cx]
    prev=dark
close();json.dump(pages,open(out+'/pages.json','w'))
for i,q in enumerate(pages):print(i,q['a'],q['b'],len(q['cur']),q['cur'][:1],q['cur'][-1:])
