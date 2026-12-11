import json,re,subprocess,numpy as np,wave,os
SR=44100
O='.'
def load(p,af=None):
    if p.endswith('.raw'):  # pcm_44100 s16le from ElevenLabs
        return np.fromfile(p,dtype=np.int16).astype(np.float32)/32768.0
    cmd=['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-ac','1','-ar',str(SR),'-f','s16le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,dtype=np.int16).astype(np.float32)/32768.0
def save(x,p):
    with wave.open(p,'wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes())
def fx(x,af):
    """run an ffmpeg filter chain on a float array"""
    r=subprocess.run(['ffmpeg','-v','error','-f','s16le','-ar',str(SR),'-ac','1','-i','-','-af',af,'-ac','1','-ar',str(SR),'-f','s16le','-'],input=(np.clip(x,-1,1)*32767).astype(np.int16).tobytes(),capture_output=True,check=True).stdout
    y=np.frombuffer(r,dtype=np.int16).astype(np.float32)/32768.0
    return y[:len(x)] if len(y)>=len(x) else np.concatenate([y,np.zeros(len(x)-len(y),np.float32)])
def env_db(x,hop=0.005,win=0.010):
    h=int(hop*SR); w=int(win*SR); n=max(1,(len(x)-w)//h)
    idx=np.arange(n)*h
    e=np.array([np.mean(x[i:i+w]**2) for i in idx])
    return 10*np.log10(e+1e-12), h
def rms_db(s): return float(20*np.log10(np.sqrt(np.mean(s**2))+1e-6)) if len(s) else -120.0
def norm(t): return re.sub(r"[^a-z0-9']","",t.lower().replace('’',"'"))
FILL={'uh','um','er','ah','hmm','mm'}
def toks(s): return [t for t in re.sub(r"[^a-z0-9' ]"," ",s.lower().replace('’',"'").replace('-',' ')).split() if t not in FILL]
def wer(ref,hyp):
    r,h=toks(ref),toks(hyp); d=np.zeros((len(r)+1,len(h)+1),int); d[:,0]=range(len(r)+1); d[0,:]=range(len(h)+1)
    for i in range(1,len(r)+1):
        for j in range(1,len(h)+1): d[i,j]=min(d[i-1,j]+1,d[i,j-1]+1,d[i-1,j-1]+(r[i-1]!=h[j-1]))
    return d[-1,-1]/max(len(r),1)
def silence_runs(x,thr_db):
    e,h=env_db(x); s=e<thr_db; runs=[]; i=0
    while i<len(s):
        if s[i]:
            j=i
            while j<len(s) and s[j]: j+=1
            runs.append((i*h+int(0.005*SR), j*h+int(0.005*SR)))  # sample range (window centre-ish)
            i=j
        else: i+=1
    return runs
def silence_thr(x):
    e,_=env_db(x); speech=np.percentile(e,95)
    return float(min(-45.0, speech-35.0))
def gap_at(runs,t_end,t_start,slack=0.06):
    """longest silent run overlapping [t_end-slack, t_start+slack]; returns (a,b) samples or None"""
    lo=int((t_end-slack)*SR); hi=int((t_start+slack)*SR); best=None
    for a,b in runs:
        if b<=lo or a>=hi: continue
        if best is None or (b-a)>(best[1]-best[0]): best=(a,b)
    return best
# ---- pitch (YIN, numpy; DSP only, no speech model) ----
def yin(x,fmin=70,fmax=400,hop=0.01,win=0.04,thr=0.15):
    h=int(hop*SR); w=int(win*SR); tmax=int(SR/fmin); tmin=int(SR/fmax)
    xs=x[::2]; sr2=SR//2; h2=h//2; w2=w//2; tmax2=tmax//2; tmin2=tmin//2
    n=max(0,(len(xs)-w2-tmax2)//h2); f0=np.full(n,np.nan); en=np.zeros(n)
    for k in range(n):
        i=k*h2; fr=xs[i:i+w2+tmax2]
        en[k]=np.mean(fr[:w2]**2)
        if en[k]<1e-6: continue
        d=np.array([np.sum((fr[:w2]-fr[t:t+w2])**2) for t in range(tmax2)])
        cm=d.copy(); cm[0]=1; cs=np.cumsum(d[1:]); cm[1:]=d[1:]*np.arange(1,tmax2)/(cs+1e-12)
        cand=np.where(cm[tmin2:]<thr)[0]
        if len(cand)==0: continue
        t=cand[0]+tmin2
        while t+1<tmax2 and cm[t+1]<cm[t]: t+=1
        f0[k]=sr2/t
    return f0,h
def st(f,ref=100.0): return 12*np.log2(f/ref)
