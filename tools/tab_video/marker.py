# marker track + one picture for each pass. gz2.py video dir thr y0 y1 (rows of line 1 in the crop) y2 y3
import cv2,sys,json,numpy as np,subprocess
v,D,th=sys.argv[1],sys.argv[2],float(sys.argv[3]);Y=[tuple(map(int,sys.argv[4:6])),tuple(map(int,sys.argv[6:8]))]
FPS=30;H,W=460,1660
p=subprocess.Popen(['ffmpeg','-v','error','-i',v,'-vf',f'crop={W}:{H}:260:620,fps={FPS}','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
tr=[];i=0;P=[];last=None;fr=[]
def flush(e):
    if fr:cv2.imwrite(f'{D}/p{len(P)-1:02d}.png',np.median(np.stack(fr[::max(1,len(fr)//9)][:9]),0).astype(np.uint8));fr.clear()
prev=None
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3:break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3);t=i/FPS;i+=1;q=a.astype(np.int16);B,G,R=q[...,0],q[...,1],q[...,2]
    best=None
    for ln,(y0,y1) in enumerate(Y):
        s=np.clip(G[y0:y1]*2-R[y0:y1]-B[y0:y1],-3,40).mean(0);s=np.convolve(s,np.ones(25)/25,'same');x=int(s.argmax())
        if s[x]>th and (best is None or s[x]>best[2]):
            w=np.where(s>s[x]*.55)[0];w=w[abs(w-x)<40];best=(ln,float(w.mean()),float(s[x]))
    g=(a.max(2)<110)[::2,::2]
    new=False
    if best and last and (best[0]<last[0] or (best[0]==last[0] and best[1]<last[1]-300)):new=True
    if not P or new:
        flush(t);P.append(dict(a=t,b=t,cur=[]))
    if best:P[-1]['cur'].append((round(t,3),*[round(z,1) for z in best]));last=best
    P[-1]['b']=t
    if i%10==0:fr.append(a.copy())
flush(0);json.dump(P,open(D+'/gz.json','w'))
for k,q in enumerate(P):print(k,round(q['a'],2),round(q['b'],2),len(q['cur']),q['cur'][:1],q['cur'][-1:])
