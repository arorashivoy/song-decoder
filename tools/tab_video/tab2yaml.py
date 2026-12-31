"""Turn notes.json into the note lines of song.yaml."""
import json
def build(D,bends=(),fixes=(),g=0,t0=0,t1=1e9,skip=(),shift=0.02):
    N=[n for n in json.load(open(D+'/notes.json')) if n['g']==g and t0<=n['t']<t1]
    for t,s,f in fixes:
        c=[n for n in N if n['s']==s and abs(n['t']-t)<.05]
        assert c,('fix',t,s)
        c[0]['f']=f
    N=[n for n in N if not any(abs(n['t']-t)<.05 and n['s']==s for t,s in skip)]
    # one time for each column
    N.sort(key=lambda n:n['t']);col=[]
    for n in N:
        if col and n['t']-col[-1][0]['t']<.045 and all(m['s']!=n['s'] for m in col[-1]) and (n['t']-col[-1][0]['t']<.03 or all(m['small']==n['small'] for m in col[-1])):col[-1].append(n)
        else:col.append([n])
    out=[];last={};T=0
    for c in col:
        t=round(sum(n['t'] for n in c)/len(c)+shift,2);t=max(t,round(T+.01,2));T=t
        for n in sorted(c,key=lambda n:n['s']):
            if len({m['small'] for m in c})>1:n=dict(n,small=0)
            s=n['s'];p=last.get(s)
            if n['f']=='X':
                out.append(dict(t=t,s=s,f=0,tech='x',sure='high'));last[s]=None;continue
            a=dict(t=t,s=s,f=int(n['f']),sure='high' if n['r']>=.8 or n['fix'] else 'medium')
            if p:
                kind=(p['n']['next'] or ('','',0))[1];d=a['f']-p['f']
                if d and t-p['t']<1.2:
                    if (kind=='/' and d>0) or (kind=='\\' and d<0):
                        a['tech']=kind
                        if p['n']['small'] and p.get('out') in out and len([q for q in out if q['t']==p['out']['t']])>=1:
                            a['from']=p['f'];out.remove(p['out'])
                    elif kind:a['tech']='h' if d>0 else 'p'
            if n['tie']:
                if p:last[s]=dict(p,n=n)
                continue
            if n['vib'] and not any(q['t']==t and q.get('vib') for q in out):a['vib']=True
            for bt,bs,am,rel in bends:
                if bs==s and abs(bt-n['t'])<.05:
                    a['bend']=am;a['hold']=rel if rel else 9;n['bent']=1
            out.append(a);last[s]=dict(n=n,f=a['f'],t=t,out=a)
    # a group such as 5-6-5 under one arc
    for i in range(1,len(out)-1):
        a,b,c=out[i-1:i+2]
        if a['s']==b['s']==c['s'] and a['f']==c['f']!=b['f'] and c['t']-a['t']<.45 and 'x' not in(a.get('tech'),b.get('tech'),c.get('tech')) and (b.get('tech') in('h','p') or c.get('tech') in('h','p')):
            up=b['f']>a['f'];b['tech']='h' if up else 'p';c['tech']='p' if up else 'h'
    miss=[b for b in bends if not any(abs(b[0]-n['t'])<.05 and n['s']==b[1] and n.get('bent') for n in N) and t0<=b[0]<t1]
    if miss:print('no note for the bend',miss)
    return out
def line(a):return '      - {'+', '.join(f"{k}: "+(str(v).lower() if isinstance(v,bool) else json.dumps(v) if isinstance(v,str) and k!='sure' else str(v)) for k,v in a.items())+'}\n'
