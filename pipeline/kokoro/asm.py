
import json, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR=24000
M=json.load(open('out/meta.json')); S=json.load(open('stmt.json'))
t1,sr1=sf.read('tape1.flac'); t1=t1 if t1.ndim==1 else t1.mean(1)
def rms_active(x,sr):
    w=int(sr*0.05); n=len(x)//w; r=np.sqrt((x[:n*w].reshape(n,w)**2).mean(1)); r=r[r>r.max()*0.1]; return float(np.sqrt((r**2).mean()))
ref=rms_active(t1,sr1)
def fr(n): return n/SR
def snap(a,b):
    i=int(b*SR); lo=max(0,i-int(.045*SR)); hi=min(len(a)-1,i+int(.045*SR)); w=int(.008*SR)
    best=i; bv=1e9
    for j in range(lo,hi,int(.002*SR)):
        v=np.abs(a[max(0,j-w):j+w]).mean()
        if v<bv: bv=v; best=j
    return best
def fade(x):
    n=min(len(x)//4,int(.012*SR)); 
    if n>0: x=x.copy(); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n)
    return x
def cut(voice, ans, i):
    m=M[f'out/{voice}_{ans}_{i}.wav']; a,_=sf.read(f'out/{voice}_{ans}_{i}.wav')
    words=[t for t in m['toks'] if any(c.isalnum() for c in t['text'])]
    segs=[]; k=0
    bounds=[]
    for u in m['units']:
        nw=len([w for w in u.replace('-',' ').split() if any(c.isalnum() for c in w)])
        ws=words[k:k+nw]; k+=nw; bounds.append((ws[0]['s'], ws[-1]['e']))
    cuts=[max(0,int((bounds[0][0]-0.05)*SR))]
    for j in range(1,len(bounds)): cuts.append(snap(a,(bounds[j-1][1]+bounds[j][0])/2))
    end=min(len(a), int((bounds[-1][1]+0.12)*SR)); cuts.append(end)
    return [fade(a[cuts[j]:cuts[j+1]]) for j in range(len(m['units']))], m['units']
sos=butter(4,[300,3400],btype='band',fs=SR,output='sos')
def phone(x, seed):
    rng=np.random.default_rng(seed)
    y=sosfilt(sos,x); y=np.tanh(1.6*y/ (np.abs(y).max()+1e-9))/np.tanh(1.6)
    return y
def build(voice, variant, filt=True):
    parts=[np.zeros(int(.35*SR))]; t=.35; units=[]
    for ans, ss in S['base']:
        key=ans; sl=ss
        if ss is None: key='k2.'+variant; sl=S['k2'][variant]
        ui=0
        for si,s in enumerate(sl):
            segs,us=cut(voice,key,si)
            for j,(g,u) in enumerate(zip(segs,us)):
                if filt: g=phone(g,ui)
                units.append({'id':f'{ans}.{ui}','ans':ans,'spk':'kessler','offmic':False,'text':u,'sent':si,'last':j==len(us)-1,'t0':round(t,4),'t1':round(t+fr(len(g)),4)})
                parts.append(g); t+=fr(len(g)); ui+=1
                gap = .17 if j<len(us)-1 else (.5 if si<len(sl)-1 else .85)
                parts.append(np.zeros(int(gap*SR))); t+=gap
    x=np.concatenate(parts)
    rng=np.random.default_rng(7); hiss=sosfilt(sos,rng.standard_normal(len(x)))*0.0025
    tt=np.arange(len(x))/SR; hum=0.0015*np.sin(2*np.pi*120*tt)
    x=x*(ref/rms_active(x,SR)) + hiss + hum
    x=x/ max(1,np.abs(x).max()/0.89)
    return x, units, t
out={}
for voice in sys.argv[1].split(','):
    for v in S['k2']:
        x,units,t=build(voice,v)
        name=f'tape3.{v}'
        sf.write(f'asm/{voice}/{name}.flac', x, SR)
        json.dump({'name':name,'dur':round(len(x)/SR,2),'units':units}, open(f'asm/{voice}/{name}.json','w'), indent=1)
    # demo of splices as the engine plays them (gap .18 bare, .26 comma, .52 sentence end)
    x,units,_=build(voice,'smear'); x2={u['id']:x[int(u['t0']*SR):int(u['t1']*SR)] for u in units}
    def piece(ids):
        o=[]
        for n,i in enumerate(ids):
            o.append(x2[i])
            if n<len(ids)-1:
                tx=[u for u in units if u['id']==i][0]['text']; o.append(np.zeros(int((.52 if tx[-1] in '.?!' else .26 if tx[-1]==',' else .18)*SR)))
        return np.concatenate(o)
    k3=[u['id'] for u in units if u['ans']=='k3']; k4=[u['id'] for u in units if u['ans']=='k4']; k6=[u['id'] for u in units if u['ans']=='k6']
    demo=[piece(['k3.3','k3.5'])+0, np.zeros(SR), piece(['k4.0','k4.2']), np.zeros(SR), piece(['k6.0','k6.1','k6.4'])]
    sf.write(f'asm/{voice}/demo.wav', np.concatenate(demo), SR)
    print(voice, [u['id']+':'+u['text'] for u in units if u['ans'] in ('k3','k4','k6')])
print('ref', ref)
