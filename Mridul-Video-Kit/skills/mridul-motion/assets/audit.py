"""Check organization and file integrity. Manual creative review is still required."""
from settings import *
import hashlib,csv
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').digest()
errors=[]
def check(ok,what):
    if not ok:errors.append(what)
required={'AGENTS.md','PROJECT.md','01_Brief','02_Originals','03_Assets','04_Edit','05_Audio','06_Captions','07_Previews','08_Renders','09_Delivery','10_QA'}
found={p.name for p in PROJECT.iterdir()}
for name in sorted(required-found):errors.append('Missing '+name)
for name in sorted(found-required-{'.git','.gitignore','.DS_Store','desktop.ini'}):errors.append('Unfiled '+name)
for d in sorted(required):
    if d[:2].isdigit():check((PROJECT/d/VERSION if int(d[:2])>=4 else PROJECT/d).is_dir(),'Folder '+d)
if CFG.get('sha256'):
    voice=PROJECT/CFG['voice']
    check(voice.is_file() and digest(voice).hex()==CFG['sha256'],'Original voice missing or changed')
delivery=PROJECT/'09_Delivery'/VERSION
items=[RENDERS/MASTER,PREVIEWS/'proof.jpg']
if CFG['captions']:items.append(SUBS/'captions.srt')
credits=PROJECT/'03_Assets/credits.csv'
check(credits.is_file(),'Missing asset register')
if credits.exists() and len(credits.read_text(encoding='utf-8-sig').strip().splitlines())>1:items.append(credits)
for p in items:
    target=delivery/p.name
    check(p.is_file() and target.is_file() and p.stat().st_size and digest(p)==digest(target),'Missing or mismatched '+p.name)
for p in delivery.glob('*'):
    check(p.name in {i.name for i in items},'Review extra delivery item '+p.name)
review=PROJECT/'10_QA'/VERSION/'review.md'
check(review.is_file() and 'Review pending' not in review.read_text(encoding='utf8'),'QA pending')
log=PROJECT/'PROJECT.md'
check(log.is_file() and MASTER in log.read_text(encoding='utf8'),'Update PROJECT.md with master')
if errors:raise SystemExit('\n'.join(errors))
print('Organization checks passed for',VERSION)
