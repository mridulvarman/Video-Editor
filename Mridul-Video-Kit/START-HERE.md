# Mridul Video Kit

## Daily use

For video work, start with the [Mridul Video Kit master skill](skills/mridul-video-kit/SKILL.md). It selects one renderer and loads the specialist guides needed for the brief.

The kit's original visual direction is published under Mridul Barman. Start with the [visual direction and skill choices](docs/MRIDUL-BARMAN-DIRECTION.md).

Open PowerShell in the inner kit folder containing this guide. Keep the outer Projects folder and originals in place.

- [Find a skill by task](docs/SKILLS.md)
- [Plan an edit](docs/SHOT-PLAN.md)
- [Improve the next three films](docs/PREMIUM-PLAN.md)
- [Long-term architecture](PREMIUM_KIT_ROADMAP.md)

After setup, inspect the environment, workflows and projects.

```powershell
.\.venv\Scripts\python.exe tools\kit.py doctor
.\.venv\Scripts\python.exe tools\kit.py routes
.\.venv\Scripts\python.exe tools\kit.py projects
```

Replace the sample name and recording path for a fresh film. Creation copies the recording and sets up v001 with a shot plan. Transcription and rendering follow separately.

```powershell
.\.venv\Scripts\python.exe tools\kit.py new-project MyFilm --voice "..\video-2\Voice\abc.mp3"
.\.venv\Scripts\python.exe tools\kit.py validate-project MyFilm
```

Editorial defaults to 1080 × 1920 at 24 fps. Use `--style paper` for 30 fps illustrated films. These two Mridul Motion presets support creation. Other routes use their own guides.

Check an existing export or run the tests with a disposable 10-second fixture.

```powershell
.\.venv\Scripts\python.exe tools\kit.py validate-project 2026-12-17_ABC --version v004 --delivery --fps 24
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

Doctor checks dependency presence. Validation checks folder structure and, for new managed projects, settings and source hashes. Delivery mode probes stream metadata. Give legacy projects an explicit frame-rate target. Playback, loudness, rights, captions and creative review remain separate.

## Prompt to give any AI editor

Share [AI-HANDOFF.md](../AI-HANDOFF.md) with the assistant. It gives workspace paths, workflow selection, version rules and delivery checks. Use the prompt at the end to specify the film and what you want delivered. For the folder map, see [the workspace guide](../START-HERE.md).

## Setup for a new computer

1. Install Python 3.11 or 3.12 and Node.js with npm. Run python setup_tools.py --check to inspect the current Python environment and PATH.
2. To download the core motion dependencies and Chromium, run python setup_tools.py from this folder. It creates a local .venv. Use .venv\Scripts\python.exe on Windows or .venv/bin/python on macOS/Linux for all project commands. Use absolute paths when working outside the kit.
3. The motion renderer can use the included setup's imageio-ffmpeg executable. For FFprobe QA and other skills that invoke command-line FFmpeg directly, install FFmpeg and FFprobe on PATH.
4. Create the project using the virtual environment Python, skills/mridul-motion/scripts/new.py, the style paper or editorial, a new external folder, then --voice followed by the recording path. Follow the skill for authoring. For 3D, run python setup_tools.py --project followed by the full path to that project's 04_Edit/v001. Repeat for a new revision that uses 3D.
5. Speech recognition models download separately on first use. Use local models where available. Supporting skills such as editor-v1 have separate requirements including HyperFrames and possibly WSL. See their own SKILL.md before using them.

This archive contains skills, source, fonts, licenses, project automation and a dependency installer. It excludes runtimes, browser binaries, third-party packages, model weights, personal recordings and previous project exports. A fresh installation needs internet. The AI must author a timeline for each recording. Demo scenes are for testing only.
