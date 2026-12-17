"""Install the core local motion toolchain in a private environment."""
import sys
import subprocess as sp
import shutil
import venv
from pathlib import Path

root = Path(__file__).resolve().parent
env = root / '.venv'
py = env / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')

if sys.version_info < (3, 11):
    sys.exit('Install Python 3.11 or newer first.')

if '--check' in sys.argv:
    import importlib.util as util
    for module in ('numpy', 'PIL', 'cv2', 'playwright', 'faster_whisper', 'imageio_ffmpeg'):
        print(module, 'available' if util.find_spec(module) else 'missing')
    for tool in ('ffmpeg', 'ffprobe', 'node', 'npm'):
        print(tool, shutil.which(tool) or 'not on PATH')
    sys.exit()

if not py.exists():
    venv.create(env, with_pip=True)


def run(*args):
    sp.run(args, check=True)


run(py, '-m', 'pip', 'install', 'numpy', 'pillow', 'opencv-python', 'imageio-ffmpeg', 'playwright', 'faster-whisper')
run(py, '-m', 'playwright', 'install', 'chromium')

if '--project' in sys.argv:
    folder = Path(sys.argv[sys.argv.index('--project') + 1]).resolve()
    if not (folder / 'objects.js').exists():
        sys.exit('Supply the 04_Edit/vNNN directory.')
    npm = shutil.which('npm.cmd') or shutil.which('npm')
    if not npm:
        sys.exit('Install Node.js with npm for 3D rendering.')
    run(npm, 'install', '--prefix', str(folder), '--ignore-scripts', '--no-audit', '--no-fund', 'three@0.186.1')

run(py, '-c', 'import cv2,numpy,PIL,playwright,faster_whisper,imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())')
