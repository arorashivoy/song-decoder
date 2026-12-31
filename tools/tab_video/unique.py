# find the different pages: uq.py dir
import cv2,json,sys,numpy as np
D=sys.argv[1];P=json.load(open(D+'/gz.json'));K=[];m=[]
for k in range(len(P)):
    a=cv2.imread(f'{D}/p{k:02d}.png')
    if a is None:m.append(-1);continue
    g=cv2.dilate((a.max(2)<110).astype(np.uint8),np.ones((3,3)));e=(a.max(2)<110)
    for j,(g2,e2,_) in enumerate(K):
        if (e&(g2==0)).sum()+(e2&(g==0)).sum()<25:m.append(j);break
    else:K.append((g,e,a));m.append(len(K)-1)
print(m)
for j in range(0,len(K),4):cv2.imwrite(f'{D}/u{j//4}.png',np.vstack([cv2.putText(a.copy(),f'u{j+i}',(1600,30),0,.8,(0,0,255),2) for i,(_,_,a) in enumerate(K[j:j+4])]))
