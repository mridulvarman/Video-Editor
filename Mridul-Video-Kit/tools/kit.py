"""Local kit commands. No network access, installs, or changes to existing films."""
import argparse
from fractions import Fraction
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ROOT.parent / "Projects"
FOLDERS = "01_Brief 02_Originals 03_Assets 04_Edit 05_Audio 06_Captions 07_Previews 08_Renders 09_Delivery 10_QA".split()
ROUTES = json.loads((ROOT / "shared/routes.json").read_text(encoding="utf8"))


def probe(path):
    result = sp.run(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                     "-of", "json", str(path.resolve())], capture_output=True, check=True)
    return json.loads(result.stdout)


def doctor():
    missing = []
    for name in ("ffmpeg", "ffprobe", "node", "npm"):
        binary = shutil.which(name)
        print(name, binary or "MISSING")
        if not binary:
            missing.append(name)
    for name in ("numpy", "PIL", "cv2", "playwright", "faster_whisper", "imageio_ffmpeg"):
        installed = importlib.util.find_spec(name) is not None
        print(name, "found" if installed else "MISSING")
        if not installed:
            missing.append(name)
    index = (ROOT / "docs/SKILLS.md").read_text(encoding="utf8")
    actual = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
    listed = set(re.findall(r"\.\./skills/([^/]+)/SKILL.md", index))
    print(len(actual), "skills,", len(ROUTES), "routes")
    missing.extend(sorted(actual ^ listed))
    missing.extend(r["engine"] for r in ROUTES if r["engine"] not in actual)
    if missing:
        raise ValueError("Check dependencies or skill index: " + ", ".join(missing))


def project_path(name):
    p = Path(name)
    if not p.is_absolute() and len(p.parts) == 1 and name != ".":
        p = PROJECTS / name
    return p.resolve()


def create(args):
    p = project_path(args.project)
    if p.parent != PROJECTS.resolve() or p.exists() or p.is_symlink():
        raise ValueError("Use a new folder name directly under Projects")
    route = next(r for r in ROUTES if r["preset"] == args.style)
    fps = args.fps or route["fps"]
    command = [sys.executable, str(ROOT / "skills/mridul-motion/scripts/new.py"),
               args.style, str(p), "--fps", str(fps)]
    if args.voice:
        voice = Path(args.voice).resolve(strict=True)
        if not any(x["codec_type"] == "audio" for x in probe(voice)["streams"]):
            raise ValueError("Voice input has no audio stream")
        command += ["--voice", str(voice)]
    sp.run(command, check=True)
    cfg = json.loads((p / "04_Edit/v001/project.json").read_text(encoding="utf8"))
    plan = {"schema":"mvid-kit/project/2.0", "projectId":p.name, "engine":route["engine"],
            "enginePreset":args.style, "output":{"width":1080, "height":1920, "fps":fps},
            "source":{"media":cfg["voice"], "sha256":cfg.get("sha256","")}}
    (p / "01_Brief/kit.json").write_text(json.dumps(plan, indent=2), encoding="utf8")
    shutil.copyfile(ROOT / "docs/SHOT-PLAN.md", p / "01_Brief/SHOT-PLAN.md")
    validate(p)


def versions(p):
    return sorted({f.name for d in FOLDERS[3:] for f in (p/d).glob("v*")
                   if f.is_dir() and re.fullmatch(r"v[0-9]{3,}", f.name)},
                  key=lambda v: int(v[1:]))


def validate(p, version=None, delivery=False, fps=None):
    absent = [d for d in FOLDERS if not (p/d).is_dir()]
    absent += [f for f in ("AGENTS.md","PROJECT.md") if not (p/f).is_file()]
    vs = versions(p)
    if absent or not vs:
        raise ValueError(f"{p.name}: missing {absent or ['version folders']}")
    selected = version or vs[-1]
    if selected not in vs:
        raise ValueError("Unknown revision " + selected)
    absent = [d for d in FOLDERS[3:] if not (p/d/selected).is_dir()]
    if absent:
        raise ValueError(f"{selected} missing in {absent}")
    meta = p / "01_Brief/kit.json"
    target = None
    if meta.is_file():
        m = json.loads(meta.read_text(encoding="utf-8-sig"))
        if m["projectId"] != p.name or m["schema"] != "mvid-kit/project/2.0":
            raise ValueError("Project identity mismatch")
        target = m["output"]
        if (target["width"],target["height"]) != (1080,1920) or target["fps"] not in (24,30):
            raise ValueError("Unexpected motion preset")
        cfg = json.loads((p/"04_Edit"/selected/"project.json").read_text(encoding="utf-8-sig"))
        if cfg["fps"] != target["fps"] or cfg["style"] != m["enginePreset"] or m["engine"] != "mridul-motion":
            raise ValueError("Engine settings differ from project target")
        if selected == "v001" and (cfg["voice"],cfg.get("sha256","")) != (m["source"]["media"],m["source"]["sha256"]):
            raise ValueError("Initial voice metadata changed")
        if cfg["voice"]:
            voice = (p/cfg["voice"]).resolve()
            if not voice.is_relative_to((p/"02_Originals").resolve()):
                raise ValueError("Voice outside originals")
            with voice.open("rb") as stream:
                if hashlib.file_digest(stream, "sha256").hexdigest() != cfg["sha256"]:
                    raise ValueError("Voice checksum mismatch")
        elif delivery:
            raise ValueError("No voice configured")
    else:
        print("Legacy project, no shared settings or source hash checked")
    print(p.name, selected, "structure OK")
    if not delivery:
        return
    files = list((p/"09_Delivery"/selected).glob("*.mp4"))
    if not files:
        raise ValueError("No delivery MP4 for " + selected)
    for f in files:
        streams = probe(f)["streams"]
        video = next((s for s in streams if s["codec_type"]=="video"), None)
        if not video or not any(s["codec_type"]=="audio" for s in streams):
            raise ValueError("Missing picture or audio")
        rate = Fraction(video["avg_frame_rate"])
        size = (video["width"],video["height"])
        if target and size != (target["width"],target["height"]):
            raise ValueError("Resolution mismatch")
        if (fps and rate != fps) or (target and rate != target["fps"]):
            raise ValueError(f"FPS mismatch: {rate}")
        print(f.name, size, rate, "fps, audio present")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for title in ("doctor","routes","projects"):
        sub.add_parser(title)
    for title in ("new-project","validate-project"):
        q = sub.add_parser(title)
        q.add_argument("project")
        q.add_argument("--fps", type=int, choices=[24,30])
        if title=="new-project":
            q.add_argument("--voice")
            q.add_argument("--style", choices=["editorial","paper"], default="editorial")
        else:
            q.add_argument("--version")
            q.add_argument("--delivery", action="store_true")
    a = parser.parse_args()
    if a.action=="doctor":
        doctor()
    elif a.action=="routes":
        for r in ROUTES:
            print(r["use"], "->", r["engine"], r["preset"], r["fps"] or "configurable")
    elif a.action=="projects":
        for p in sorted(PROJECTS.iterdir()):
            if p.is_dir() and (p/"04_Edit").is_dir():
                vs = versions(p)
                ready = [v for v in vs if any((p/"09_Delivery"/v).glob("*.mp4"))]
                print(p.name,"latest folder",vs[-1] if vs else "-", "latest MP4",ready[-1] if ready else "-")
    elif a.action=="new-project":
        create(a)
    else:
        if a.fps and not a.delivery:
            parser.error("--fps validation needs --delivery")
        validate(project_path(a.project),a.version,a.delivery,a.fps)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, sp.CalledProcessError, ZeroDivisionError) as exc:
        sys.exit(f"Kit check failed: {exc}")

