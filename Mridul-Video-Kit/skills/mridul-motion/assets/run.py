"""Proof and render an authored timeline. Run from the new project directory."""
import sys,math,csv,subprocess as sp
from settings import *
from illustrate import *
from timeline import SHOTS,DARK,BEATS,draw,cues,DEMO,ED
from sound import CueBus,read_audio,pad_chords
assert BEATS[0][0]==0
for j,(a,b,w,at) in enumerate(BEATS):
    assert a<b and a<=at<b and (not j or BEATS[j-1][1]==a)
SCENES=[Scene(a,b,draw,w,at,index=j) for j,(a,b,w,at) in enumerate(BEATS)]
N=math.ceil(BEATS[-1][1]*FPS-1e-7)
caps=[]
if CFG['captions']:
    caps=[(0,1.5,'Think'),(1.5,3,'deeply.')] if DEMO else load_srt(SUBS/'captions.srt')
    if not caps:raise ValueError('Missing captions')
def frame(n):
    t=n/FPS
    scene=next(x for x in SCENES if x.start<=t<x.end)
    k=CFG['samples']
    assert k in (1,4,8)
    acc=np.zeros((H,W,3),np.uint16)
    for j in range(k):
        sub=max(scene.start,min(scene.end-1e-8,t+((j+.5)/k-.5)/(2*FPS)))
        im=c.resize(BGS[0],(W,H))
        draw(Ctx(im,sub,scene))
        acc+=im
    im=c.convertScaleAbs(acc,alpha=1/k)
    for object_id,start,end in SHOTS:
        if start<=t<end:
            asset=FRAMES/f'f{n}.jpg'
            if not asset.is_file(): raise FileNotFoundError(asset)
            layer=c.cvtColor(c.imdecode(np.frombuffer(asset.read_bytes(),np.uint8),1),c.COLOR_BGR2RGB)
            h,w=layer.shape[:2]
            x,y=CFG.get('insert_xy',{}).get(str(object_id),[(W-w)//2,572 if ED else 310])
            im[y:y+h,x:x+w]=layer
    d=Ctx(im,t,scene)
    col=INK if ED and scene.index not in DARK else CREAM
    for j,line in enumerate(scene.word.split('|')):
        alpha=ease((t-scene.word_at-j*.065)/.19)
        if not d.label(line,(370+j*147 if ED else 1420),150 if ED else 89,col,'headline' if ED else 'display',alpha=alpha):
            raise ValueError('Headline overflow')
    for a,b,s in caps:
        if a>=scene.start and b<=scene.end and t>=scene.word_at and s.strip().upper()==scene.word.replace("|"," ").strip().upper():continue
        if a<=t<b:
            if not d.label(s,1630,55,col,'cap',upper=False):raise ValueError('Caption overflow')
            break
    return im
def proof():
    tiles=[c.resize(frame(min(N-1,round((s.start+.73*(s.end-s.start))*FPS))),(216,384),interpolation=3) for s in SCENES]
    cols=min(5,len(tiles))
    while len(tiles)%cols:tiles.append(np.zeros_like(tiles[0]))
    Image.fromarray(np.vstack([np.hstack(tiles[j:j+cols]) for j in range(0,len(tiles),cols)])).save(PREVIEWS/'proof.jpg',quality=96)
def render():
    if DEMO and CFG['voice']:raise ValueError('Author timeline.py and set DEMO=False before using a voice')
    if not DEMO and not CFG['voice']:raise ValueError('Set voice in project.json')
    if (RENDERS/MASTER).exists() or (PREVIEWS/'test.mp4').exists():raise FileExistsError('Start a new version before rendering')
    bus=CueBus(N/FPS)
    cues(bus)
    if any(not 0<=ev[0]<N for ev in bus.events):raise ValueError('Cue outside timeline')
    n=N*(48000//FPS)
    audio=np.zeros((n,2),np.float32)
    if CFG['voice']:
        vo=read_audio(PROJECT/CFG['voice'])
        if len(vo)>n:raise ValueError('Extend the final scene to cover the complete voice')
        audio[:len(vo)]=vo
    audio+=bus.bus[:,None]
    if CFG.get('pad',True):
        pad=pad_chords(n)*.30
        fade=min(n//2,48000)
        pad[-fade:]*=np.linspace(1,0,fade)[:,None]
        audio+=pad
    audio*=min(1,.86/max(.001,abs(audio).max()))
    with open(AUDIO/'cues.csv','w',newline='') as f:csv.writer(f).writerows(sorted(bus.events))
    sp.run([FF,'-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-c:a','pcm_s24le',str(AUDIO/'mix.wav')],input=audio.tobytes(),check=True)
    path=PREVIEWS/'test.mp4' if DEMO else RENDERS/MASTER
    if Path(path).exists():raise FileExistsError('Version the output first')
    with sp.Popen([FF,'-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-framerate',str(FPS),'-i','-','-i',str(AUDIO/'mix.wav'),'-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-t',str(N/FPS),'-movflags','+faststart',path],stdin=sp.PIPE) as proc:
        for j in range(N):proc.stdin.write(frame(j).tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Encoder failed')
    v=c.VideoCapture(str(path));count=0
    while v.grab():count+=1
    assert count==N and v.get(5)==FPS and v.get(3)==W and v.get(4)==H
    assert np.max(abs(read_audio(path)))>.00001
    print(path,count,FPS,len(bus.events))
if __name__=='__main__':
    if sys.argv[1:]==['render']:render()
    else:proof()
