---
name: mridul-motion
description: Create or refine Mridul’s vertical voiceover films. Use for requests to turn a voice, script or recording into a motion graphics short, especially “like If I Live”, “Paper Thread”, “MAN style”, editorial collage, synchronized effects and animated typography. Supports illustrated and editorial presets, frame-based sound design, captions, real Three.js inserts and motion review.
---

# Mridul Motion

Choose the preset by user wording, then subject. Keep an existing project’s settings during revisions. Latest explicit instructions override every default. For a plan or review request only, stop after that deliverable. When asked to make it, proceed through export.

| Preset | Choose for | Defaults |
|---|---|---|
| paper | If I Live, reflective personal essays, illustrated journeys | 1080 × 1920, 30 FPS, uppercase serif focus words, no full captions |
| editorial | MAN, The Point, philosophical arguments, design posters, photo collage | 1080 × 1920, 24 FPS, bold uppercase sans headlines, sharp sentence-case captions and SRT |

Read references/direction.md before designing. Use the available Three.js geometry, materials, animation and lighting skills for dimensional scenes when useful. Never claim actual 3D for a flat projection. Study user references for spacing, rhythm, compositional logic and type. Keep the user's narration and create new artwork for each topic.

## Mandatory organization

Read references/editor-guide.md before every edit. Follow its folder and handoff rules for every project, including edits in other software. Never leave generated files at project root. The starter copies the guide into each new project as AGENTS.md. Use --revision on the same project to branch the latest editable version. Work inside 04_Edit/vNNN. Run audit.py before handoff. A failed audit means the project is incomplete.

## Production

1. Locate the intended recording and existing script, clean voice, word timings and effects stems. Probe actual decoded length. Preserve the full supplied edit, speed, pitch and pauses unless asked to cut. Transcribe locally with word timestamps if needed. Check names, numbers, ambiguous words and the last phrase against the recording. Keep local work private. Avoid paid services, generation credits, publishing and uploads unless expressly requested.
2. Run the bundled scripts/new.py with Python, a preset, a new project directory and --voice followed by the recording path. Pass --ffmpeg with a discovered executable if FFmpeg is outside PATH. Optional overrides are --fps 24 or 30, --captions and --no-captions. The starter copies the engine, font licenses and optional WebGL source. Use references/production.md for implementation and checks.
3. Plan a beat sheet with spoken phrase, absolute time, one focus phrase, unique art, object trajectory, sound event and transition. Plan the ending with the opening. Design around this script. The starter is a timing test. Replace its timeline and artwork before rendering the user's voice.
4. Inspect representative frames, every shot and fast transitions before the full render. Fix clipping, duplicate imagery, disconnected movement, weak metaphors and early text. Build sound cues from the final animation times. Preserve clean voice. When replacing an old mix, isolate or rebuild old effects before adding new ones.
5. Deliver a new versioned MP4, a preview sheet, editable subtitles when enabled, and credits for sourced media. Verify frame count, timing, decoded sound and visual transitions. State any unverified aspects or meaningful substitutions. Keep earlier versions untouched.
