"""Sample-accurate typing, adjustable stem gains and picture-preserving audio revisions."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory
import wave
import numpy as np

FF=os.getenv('FFMPEG','ffmpeg')
RATE=48000
STEP=RATE//60

def read(path,channels=2):
    data=sp.check_output([FF,'-v','error','-nostdin','-i',str(path),'-map','0:a:0','-ar',str(RATE),
                          '-ac',str(channels),'-f','f32le','pipe:1'])
    return np.frombuffer(data,dtype='<f4').reshape(-1,channels)

def save(path,x):
    if path.exists():
        raise FileExistsError(f'Choose a new output for this revision: {path}')
    if not np.isfinite(x).all() or np.max(abs(x))>=1:
        raise ValueError('Clipping or invalid samples. Reduce mixing levels.')
    with wave.open(str(path),'wb') as out:
        out.setparams((2,2,RATE,0,'NONE','NONE'))
        out.writeframes(np.rint(x*32767).astype('<i2').tobytes())

def keyboard(job,spec,folder):
    rows=json.loads((job/'cues.json').read_text(encoding='utf8'))
    if [(r['text'],r['start'],r['end_exclusive']) for r in rows]!=[(r['text'],r['start'],r['action']) for r in spec['prompts']]:
        raise ValueError('Refresh cues with short.py plan after changing the script')
    rng=np.random.default_rng(7801)
    def key(name,body,tail):
        if folder:
            files=sorted(folder.glob(name+'*.wav'))
            if not files:
                raise ValueError(f'Missing {name}*.wav in {folder}')
            taps=[read(p,1)[:,0][:6000].copy() for p in files]
        else:
            # Original rounded key-down, case resonance and quiet return for previews.
            t=np.arange(4100)/RATE
            taps=[]
            for _ in range(5):
                hz=body*rng.uniform(.93,1.07)
                transient=rng.standard_normal(len(t))
                shell=np.sin(2*np.pi*hz*t)+.5*np.sin(2*np.pi*hz*2.24*t)
                delta=np.maximum(0,t-.047)
                tap=(shell+transient*.53)*np.exp(-t/tail)*np.minimum(t/.0006,1)
                tap+=.19*(np.sin(2*np.pi*hz*3*delta)+transient*.8)*np.exp(-delta/.006)*np.minimum(1,delta/.0007)
                taps.append(tap)
        for tap in taps:
            if len(tap)<500 or not np.max(abs(tap))>.0001:
                raise ValueError('Supply a trimmed, audible keystroke at least 11 ms long')
            tap[-420:]*=np.linspace(1,0,420)
            tap*=.38/max(.001,np.max(abs(tap)))
        return taps
    bank={'letter':key('key',480,.009),'space':key('space',269,.015),'send':key('send',718,.013)}
    bus=np.zeros((spec['frames']*STEP,2),np.float32)
    count=0
    for row in rows:
        last=-1
        for ev in [*row['typing'],dict(frame=row['submit'],character=None,caret_x=520)]:
            t=ev['frame']
            ch=ev['character']
            kind='send' if ch is None else 'space' if ch==' ' else 'letter'
            taps=bank[kind]
            y=taps[int(rng.integers(len(taps)))]
            y=np.interp(np.arange(0,len(y),rng.uniform(.95,1.04)),np.arange(len(y)),y)
            start=t*STEP
            y=y[:len(bus)-start]*rng.uniform(.81,1.05)*(.72 if t==last+1 else 1.)
            pan=.12*(ev['caret_x']-520)/420
            bus[start:start+len(y)]+=y[:,None]*np.sqrt([1-pan,1+pan])
            count+=ch is not None
            last=t
    # Half this fader in the default mix. Preserve all timing through revisions.
    bus*=min(.0097/np.sqrt(np.mean(bus**2)),.9/np.max(abs(bus)))
    print(count,'keystrokes plus',len(rows),'submits', 'recorded' if folder else 'synthesized')
    return bus

def mix(job,spec,settings):
    cfg=json.loads(settings.read_text(encoding='utf-8-sig'))
    tracks=cfg['stems']
    result=np.zeros((spec['frames']*STEP,2),np.float32)
    for name,value in tracks.items():
        buf=read(job/name)
        if buf.shape!=result.shape:
            raise ValueError(f'{name} must be exactly {spec["frames"]*STEP} stereo sample frames')
        result+=buf*float(value)
    gain=10**(float(cfg.get('master_db',0))/20)
    result=result*gain
    # One steady gain brings the mix to the plan's loudness ("lufs", default -14); the balance between stems stays.
    want=float(spec.get('lufs',-14))
    with TemporaryDirectory() as tmp:
        probe=Path(tmp)/'probe.wav'
        save(probe,result/max(1.,float(np.max(abs(result)))/.99))
        scale=max(1.,float(np.max(abs(result)))/.99)
        out=sp.run([FF,'-nostdin','-hide_banner','-i',str(probe),'-af','loudnorm=print_format=json','-f','null','-'],
                   capture_output=True,text=True,check=True).stderr
    have=float(json.loads(out[out.rindex('{'):out.rindex('}')+1])['input_i'])+20*np.log10(scale)
    result=result*10**((want-have)/20)
    peak=float(np.max(abs(result)))
    print(f'Mix {have:.1f} -> {want:.1f} LUFS, sample peak {20*np.log10(peak+1e-12):.1f} dBFS')
    if peak>10**(-1.5/20):
        raise ValueError(f'At {want} LUFS the mix peaks over -1.5 dBFS: lower the loudest stem or choose a lower "lufs"')
    return result

def digest(path):
    return sp.check_output([FF,'-v','error','-nostdin','-i',str(path),'-map','0:v:0',
                            '-c:v','copy','-f','hash','-hash','sha256','-'])

def remux(movie,track,out):
    if out.exists() or out.suffix.lower()!='.mp4':
        raise ValueError('Use a fresh .mp4 filename')
    with TemporaryDirectory(dir=out.parent) as tmp:
        dest=Path(tmp)/'revision.mp4'
        sp.run([FF,'-v','error','-nostdin','-i',str(movie),'-i',str(track),'-map','0:v:0','-map','1:a:0',
                '-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-movflags','+faststart',str(dest)],check=True)
        if digest(movie)!=digest(dest):
            raise ValueError('Video stream changed')
        dest.replace(out)
    print('Identical video stream verified')

if __name__=='__main__':
    root=argparse.ArgumentParser(description=__doc__)
    modes=root.add_subparsers(dest='mode',required=True)
    for action,fields in [('keys',['spec','out']),('mix',['spec','settings','out']),('remux',['movie','track','out'])]:
        p=modes.add_parser(action)
        for field in fields:
            p.add_argument(field,type=Path)
        if action=='keys':
            p.add_argument('--samples',type=Path)
    args=root.parse_args()
    if args.mode=='remux':
        remux(args.movie,args.track,args.out)
    else:
        spec=json.loads(args.spec.read_text(encoding='utf-8-sig'))
        job=args.spec.resolve().parent
        if args.mode=='keys':
            save(args.out,keyboard(job,spec,args.samples))
        else:
            save(args.out,mix(job,spec,args.settings))
