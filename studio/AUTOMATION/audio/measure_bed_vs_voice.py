import numpy as np, soundfile as sf, subprocess, re, sys
m, sr = sf.read(sys.argv[1]); v, _ = sf.read(sys.argv[2])
vv = v if v.ndim == 1 else v.mean(1); mm = m.mean(1) if m.ndim == 2 else m; n=min(len(mm),len(vv)); mm,vv=mm[:n],vv[:n]
g = np.dot(mm, vv) / np.dot(vv, vv); res = (m[:n] - (g*vv)[:,None]) if m.ndim==2 else mm-g*vv
sf.write('/tmp/claude-0/res.wav', res, sr); sf.write('/tmp/claude-0/vg.wav', g*vv, sr)
def L(f,a,b):
    o=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af',f'atrim={a}:{b},ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    r=re.findall(r'I:\s+(-?[\d.]+) LUFS',o); return r[-1] if r else 'n/a'
print('mix', L(sys.argv[1],0,60))
for w in sys.argv[3:]:
    a,b=map(float,w.split(':')); print(w,'bed',L('/tmp/claude-0/res.wav',a,b),'voice',L('/tmp/claude-0/vg.wav',a,b))
