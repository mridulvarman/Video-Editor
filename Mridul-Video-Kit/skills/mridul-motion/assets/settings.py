from pathlib import Path
import json,os,shutil
ROOT=Path(__file__).resolve().parent
CFG=json.loads((ROOT/'project.json').read_text())
FPS=CFG['fps']
assert FPS in (24,30)
FF=os.getenv('FFMPEG') or CFG['ffmpeg'] or shutil.which('ffmpeg') or 'ffmpeg'
if FF=='ffmpeg' and not shutil.which(FF):
    try:
        import imageio_ffmpeg
        FF=imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        pass
os.environ['PAPER_THREAD_FONTS']=str(ROOT/'fonts')
PROJECT=ROOT.parents[1]
VERSION=ROOT.name
AUDIO=PROJECT/'05_Audio'/VERSION
SUBS=PROJECT/'06_Captions'/VERSION
PREVIEWS=PROJECT/'07_Previews'/VERSION
RENDERS=PROJECT/'08_Renders'/VERSION
FRAMES=RENDERS/'Frames'
FRAMES.mkdir(exist_ok=True)
MASTER=f'{PROJECT.name}_{VERSION}_1080x1920_{FPS}fps.mp4'
