"""Initialize a project or branch its latest editable version."""
from pathlib import Path
import argparse, shutil, json, os, re, hashlib, csv
p=argparse.ArgumentParser()
p.add_argument('style',choices=['paper','editorial'])
p.add_argument('directory',type=Path)
p.add_argument('--voice',type=Path)
p.add_argument('--fps',type=int,choices=[24,30])
p.add_argument('--captions',action=argparse.BooleanOptionalAction)
p.add_argument('--ffmpeg')
p.add_argument('--revision',action='store_true')
a=p.parse_args()
root=a.directory.resolve()
skill=Path(__file__).resolve().parents[1]
if root.is_relative_to(skill):p.error('Choose a project outside the skill')
if a.voice and not a.voice.is_file():p.error('Missing audio')
dirs=['04_Edit','05_Audio','06_Captions','07_Previews','08_Renders','09_Delivery','10_QA']
if a.revision:
    if not (root/'PROJECT.md').is_file() or not (root/'04_Edit').is_dir():p.error('Expected an organized motion project')
    versions=[int(x.name[1:]) for d in dirs for x in (root/d).glob('v*') if re.fullmatch(r'v\d+',x.name)]
    if not versions:p.error('No previous version')
    n=max(versions)+1
    prev=f'v{n-1:03}'
    old=root/'04_Edit'/prev
    cfg=json.loads((old/'project.json').read_text())
    if cfg['style']!=a.style:p.error('Use the original style when branching')
else:
    if root.exists():p.error('Use a new project folder or --revision on an organized project')
    n=1
    for sub in ['01_Brief/References','02_Originals/Voice','02_Originals/Video','02_Originals/Music']+['03_Assets/'+x for x in ['Images','Graphics','Models','Fonts','SFX']]:
        (root/sub).mkdir(parents=True)
    shutil.copyfile(skill/'references/editor-guide.md',root/'AGENTS.md')
    (root/'PROJECT.md').write_text(f'# {root.name}\n\nBrief and source map\n\n',encoding='utf8')
    (root/'03_Assets/credits.csv').write_text('scene,file,creator,source,license,changes\n')
    cfg=dict(style=a.style,fps=30 if a.style=='paper' else 24,captions=a.style=='editorial',voice='',samples=4,ffmpeg=os.getenv('FFMPEG',''))
v=f'v{n:03}'
for d in dirs:(root/d/v).mkdir(parents=True)
dst=root/dirs[0]/v
shutil.copytree(old if a.revision else skill/'assets',dst,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','node_modules','.venv'))
if a.revision:shutil.copytree(root/'06_Captions'/prev,root/'06_Captions'/v,dirs_exist_ok=True)
if a.voice:
    voice=root/'02_Originals/Voice'/(v+'_'+a.voice.name)
    if voice.exists():p.error('Source already exists')
    shutil.copy2(a.voice,voice)
    cfg['voice']=voice.relative_to(root).as_posix()
    with voice.open('rb') as f:cfg['sha256']=hashlib.file_digest(f,'sha256').hexdigest()
if a.fps:cfg['fps']=a.fps
if a.captions is not None:cfg['captions']=a.captions
if a.ffmpeg:cfg['ffmpeg']=a.ffmpeg
(dst/'project.json').write_text(json.dumps(cfg,indent=2))
with (root/'PROJECT.md').open('a',encoding='utf8') as f:
    f.write(f"## {v} · In progress\n\n{a.style}, {cfg['fps']} FPS, captions {cfg['captions']}\n\nVoice {cfg['voice'] or 'demo'}\n\nSHA256 {cfg.get('sha256','none')}\n\nEdit 04_Edit/{v}/\n\n")
(root/'10_QA'/v/'review.md').write_text('# Review pending\n\nRecord picture, sound, sync, captions, credits and organization checks here.\n')
print(dst)
