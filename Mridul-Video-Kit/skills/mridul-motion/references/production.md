# Production guide

Read editor-guide.md. Run the Python tools from 04_Edit/vNNN inside the project. Use Python 3.11 or newer. Use Python with NumPy, Pillow (WOFF2 support), OpenCV and FFmpeg. Discover executables locally. FFMPEG overrides project.json. All times in the authored timeline are seconds except cue frame numbers.

## Authoring

- For a standalone smoke test omit --voice when creating a temporary project. Run python run.py for proof.jpg, inspect it, then python run.py render for test.mp4.
- For real films, edit timeline.py. Set DEMO=False, write contiguous BEATS from zero through the precise decoded duration, implement draw(d) per scene and replace cues(bus). Configure DARK with dark editorial scene indices. Set project.json samples to 4 or 8. Set pad false for a supplied bed. Skip cue synthesis on existing mixed audio unless replacing effects deliberately.
- d.im is RGB 1080 by 1920. d.t is absolute seconds, d.q elapsed scene time, d.p normalized progress and d.i scene index. Use d.person, d.line, d.poly, d.flower and d.portal from illustrate.py. Adapt the optional scene examples to new timings. Override run.py typography placement and style per shot as needed. Supply 06_Captions/vNNN/captions.srt when enabled. Use clean UTF-8 English or a font with appropriate script coverage.
- sound.py provides CueBus.tap, noise and hit. Call with seconds multiplied by FPS. marks() follows eased count motion. Place effects on actual contact, never just because a scene started. At 48 kHz use 2000 samples per frame at 24 FPS or 1600 at 30. If the picture changes, regenerate cues. Deliver cues.csv with the project.

## 3D inserts

When depth matters model real geometry. The optional objects.js contains the MAN signpost, balance and compass as reusable engineering examples. Add new objects for new stories. Install Three.js 0.186.1 locally only if needed. Use Python Playwright with Chromium. In timeline.py set SHOTS to tuples of object ID, absolute start and exclusive end. Add matching IDs to objects.js. Run python capture.py for previews, then python capture.py full. This produces f{frame}.jpg files. run.py composites them automatically after temporal averaging and before typography. To customize positioning use project.json insert_xy mapping string object IDs to [x,y] pixel offsets. Preview objects before enabling SHOTS in the final cut. They are already motion-blurred. Check pivots, rotation axes, surface lighting, silhouette, support points and sharp frame boundaries. Do not substitute a 2D icon for requested 3D without disclosure.

## Review and export

Run python run.py, inspect proof.jpg and a timed test of the fastest shot, then python run.py render. A real build creates a named candidate under 08_Renders/vNNN and checks geometry, decoded frame count, FPS and nonzero sound. The serial renderer prioritizes predictable output. Version the directory for revisions. Also inspect FFprobe presentation timestamps, audio duration, first and final syllables, and cue alignment against the encoded MP4. Use FFmpeg loudnorm measurement aiming near −16 LUFS, true peak below −1.4 dBTP. Adjust the mix if necessary. Verify words and framing against the actual recording before delivery.


## Handoff

Run python scripts/new.py editorial Projects/Film --voice recording.wav from the skill folder using absolute paths for the project and voice. Replace editorial with paper if applicable. For another cut reuse the project path with --revision, keeping the original preset. Shared assets belong in 03_Assets. Reinstall optional dependencies in the new edit folder if needed. Proofs and smoke tests go to 07_Previews, frames and candidate MP4 to 08_Renders, mix and cues to 05_Audio. All are versioned.

After manual review, add the actual QA findings to 10_QA/vNNN/review.md and replace the pending heading. Copy the candidate, proof.jpg, captions.srt when enabled and completed credits.csv when applicable to 09_Delivery/vNNN. Record the master filename in PROJECT.md. Run python audit.py from the editable version and resolve any failures before handoff.
