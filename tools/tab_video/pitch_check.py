# compare each note with the recording: chk.py song.yaml dir
import yaml,sys,librosa,numpy as np
d=yaml.safe_load(open(sys.argv[1]));y,sr=librosa.load(sys.argv[2]+'/mono.wav',sr=22050)
C=np.abs(librosa.cqt(y,sr=sr,hop_length=256,fmin=librosa.note_to_hz('C2'),n_bins=72));L=librosa.amplitude_to_db(C,ref=np.max)
from song_decoder import tab
op=[librosa.note_to_midi(n) for n in d['tuning']]
for s in d['sections']:
    ok=n=0;bad=[]
    for a in s['notes']:
        if a.get('tech')=='x' or 'chord' in a or 'f' not in a:continue
        m=op[a['s']-1]+a['f']-36;f=int((a['t'])*sr/256);w=L[:,f+3:f+10]
        if w.shape[1]<2 or not 0<=m<71:continue
        v=w.mean(1);k=v[max(0,m-6):m+7]
        good=v[m]>=np.sort(v)[-22] ;n+=1;ok+=good
        if not good:bad.append((a['t'],a['s'],a['f']))
    print(s['name'],f'{ok}/{n}',f'{ok/max(n,1):.2f}',bad[:6] if '-v' in sys.argv else '')
