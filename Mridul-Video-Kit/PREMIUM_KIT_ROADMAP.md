# Mridul Video Kit — Premium Architecture Roadmap

## 1. Executive direction

**Implementation status** — [Start here](START-HERE.md) for the current commands and [next priorities](docs/PREMIUM-PLAN.md). The architecture below describes future work. The working kit keeps engines in skills, preserves their version-specific project.json files and stores initial metadata in 01_Brief/kit.json. The CLI supports two creation presets and six documented routes. The three JSON schemas are starter contracts. The CLI performs targeted checks independently. Timeline mapping is tested in isolation and awaits renderer integration.

The kit already has a strong base: project organization rules, seven browser-rendered styles, local Whisper transcription, FFmpeg cutting, revision folders, and vertical 24/30 fps motion pipelines.

The kit should become a **project-aware rendering platform**:

1. Workflows choose an engine and create a project.
2. A timeline model remains authoritative.
3. Agents propose structured edits and graphics beats.
4. Renderers consume structured plans.
5. QA verifies technical and creative output.
6. Delivery contains only approved versions.

Do not combine the existing engines into one monolith. Add shared contracts and services around them.

## 2. Canonical layout

Until the extra nesting is intentionally migrated, retain `Mridul-Video-Kit\Mridul-Video-Kit\` as the canonical toolkit root and `Mridul-Video-Kit\Projects\` as the canonical project root.

Recommended target layout:

```text
Mridul-Video-Kit/
├── AGENTS.md
├── START-HERE.md
├── pyproject.toml
├── requirements.lock
├── setup_tools.py
├── tools/
│   ├── kit.py
│   ├── validate_project.py
│   └── doctor.py
├── core/
│   ├── project.py
│   ├── timeline.py
│   ├── media.py
│   ├── transcription.py
│   ├── edits.py
│   ├── graphics.py
│   ├── audio.py
│   ├── qa.py
│   └── delivery.py
├── engines/
│   ├── ai-video-editor/
│   ├── mridul-motion/
│   ├── paper-thread/
│   ├── editor-v1/
│   └── hyperframes/
├── shared/
│   ├── schemas/
│   ├── presets/
│   ├── fonts/
│   ├── sfx/
│   └── licenses/
├── apps/
│   ├── review-ui/
│   └── desktop/             # Optional future local shell
├── tests/
│   ├── core/
│   ├── engines/
│   ├── fixtures/
│   └── golden-renders/
└── projects/                 # Optional link or alias to workspace Projects
```

## 3. Engine routing

| Request | Engine | Output |
|---|---|---|
| Raw talking head, cut mistakes and silence | AI Video Editor | 16:9 cut and optional motion graphics |
| New vertical philosophical/poetic short | Mridul Motion: Paper | 1080×1920, 30 fps illustrated film |
| New vertical editorial photo collage | Mridul Motion: Editorial | 1080×1920, 24 fps captioned film |
| Pure procedural quiet vertical poetry | Paper Thread | 1080×1920, 30 fps procedural film |
| Talking-head documentary edit | Editor V1 | 16:9 documentary reconstruction |
| HTML-to-video, slides or complex compositing | HyperFrames | HTML-rendered timeline |

A routing file should expose this table to agents and scripts. No workflow should be selected only from the skill folder name.

## 4. Shared project manifest

Replace scattered project state with a versioned `project.json` at the project root:

```json
{
  "schema": "mvid-kit/project/2.0",
  "projectId": "2026-12-17-example",
  "name": "Example",
  "engine": "ai-video-editor",
  "enginePreset": "warm-canvas",
  "status": "story_approved",
  "activeVersion": "v001",
  "source": {
    "media": "02_Originals/Voice/v001_recording.mp4",
    "sha256": "<checksum>",
    "durationSeconds": 312.4
  },
  "output": {
    "width": 1920,
    "height": 1080,
    "fps": 30,
    "loudness": -14,
    "format": "mp4"
  },
  "stages": {
    "transcription": "complete",
    "cuts": "approved",
    "story": "approved",
    "render": "queued",
    "qa": "pending",
    "delivery": "pending"
  }
}
```

Keep `edit.json`, `project.json`, and engine-local JSON synchronized through the core project service. Never let scripts rewrite state independently.

## 5. Timeline as the authoritative model

Every word, cut, beat and graphic must use timeline mappings.

Source time and edited time need explicit mapping:

```json
{
  "sourceToOutput": [
    { "sourceIn": 0.0, "sourceOut": 41.2, "outputIn": 0.0 },
    { "sourceIn": 58.3, "sourceOut": 203.1, "outputIn": 41.2 }
  ]
}
```

Core operations:

- `remove_source_range`
- `remove_words`
- `trim_silence`
- `insert_note`
- `replace_word`
- `move_beat`
- `retime_graphic`
- `replace_graphic_component`

Each operation stores source, author, reason, confidence, status, and timestamp. Re-rendering remaps all dependent content automatically.

## 6. AI contracts

Create one structured contract for editing decisions:

```json
{
  "type": "retake",
  "sourceRange": [41.0, 58.3],
  "wordRange": [41, 58],
  "keep": "later",
  "confidence": 0.93,
  "reason": "The same introduction is repeated",
  "status": "pending"
}
```

Create one structured contract for graphics:

```json
{
  "id": "beat-001",
  "type": "comparison",
  "outputRange": [12.1, 18.6],
  "focusWords": ["Before", "After"],
  "component": "two-column-compare",
  "layout": "warm-canvas-right-pip",
  "entrance": "fade",
  "exit": "cut",
  "sound": ["soft_mark", "soft_slide"]
}
```

No graphics should be authored as a large, unvalidated JavaScript prompt result. Render from a component plan or validate `story.js` before rendering.

## 7. Premium graphics pipeline

The browser currently provides a strong proof of concept. Premium it in three layers:

1. **Content plan** — JSON beat and component data.
2. **Layout renderer** — reusable HTML/CSS/SVG or Canvas components.
3. **Video renderer** — Chromium, WebGL, or Three.js frame output.

Recommended reusable components:

- Title and lower third
- Word highlight
- Timed list
- Counter
- Comparison
- Timeline
- Process diagram
- Quote card
- Chart
- App mockup
- Picture-in-picture
- Chapter marker
- Face-safe footage crop
- Captions

Every component should expose:

- Text limit
- Safe-area bounds
- Entrance and exit duration
- Footage-mask behavior
- Language and font fallback
- Deterministic frame behavior
- Reduced-motion mode
- Contrast and clipping checks

## 8. HTML and CSS renderer

Use DOM/CSS for typography, cards, lists and charts. Use Canvas/SVG for illustrated art and particles. Use WebGL/Three.js only for real depth, 3D objects or reflections.

For each HTML beat, Chromium should render an isolated component to a transparent frame or a composed frame. This makes typography, wrapping and responsive layout safer than hand-positioned Canvas text.

Keep the existing Canvas engine for compatibility and fast custom effects. Add an HTML renderer behind a shared interface:

```text
Renderer
├── canvas
├── dom-html
├── svg
└── threejs
```

## 9. Quality gates

### Automated

- Source exists and is readable
- SHA256 matches the project manifest
- Language and duration match transcription
- No cut joins inside a word
- Timeline mapping round-trips correctly
- Graphics stay inside non-overlapping spans
- No text overflow or face obstruction
- Captions match the approved transcript
- Final resolution, FPS and duration match the project manifest
- True peak, loudness and audio presence are measured
- Render frame count equals expected frame count

### Visual review

- Contact sheet for every beat
- Frame-by-frame review for fast motion
- Normal-speed playback
- Caption readability on 1080×1920 and 16:9 targets
- No repeated, misaligned or stale assets
- No unverified facts or invented captions

QA should produce machine-readable results, not only a Markdown comment.

## 10. Rendering improvements

Short-term:

- Cache static layers and fonts.
- Render only graphics spans.
- Reuse unchanged frames.
- Use direct JPEG/JPEG-stream Chromium output more efficiently.
- Increase worker count only based on measured CPU/memory limits.
- Parallelize independent spans safely.
- Separate graphics encoding from final composition.
- Cache SFX generation.

Medium-term:

- Render in Chromium without per-frame base64 transfer.
- Use WebCodecs or GPU-assisted encoding where stable.
- Add LOD quality for preview versus final.
- Cache scene objects and texture uploads.
- Add resume/retry for failed frame chunks.
- Add incremental rerenders when only graphics change.

## 11. Dependency strategy

Keep one locked runtime per toolkit.

Required checks:

- Python 3.11 or 3.12
- `requirements.lock` or compiled lock file
- One FFmpeg/FFprobe version policy
- One Chromium/Playwright revision
- One Node package lock
- One Three.js version
- One font manifest and license index

Do not install project dependencies directly inside revision folders unless they are intentionally revision-scoped. Track whether packages and browser binaries came from toolkit setup or project setup.

## 12. Test strategy

### Unit tests

- Timeline mapping
- Word remapping
- Silence merges
- Frame-range planning
- Caption timing
- Source-to-output mapping

### Integration tests

- 10-second video fixture
- English transcription fixture
- Hindi transcription fixture
- Silent video rejection
- Mistake cut fixture
- Graphics span fixture
- Short render fixture

### Golden tests

- One still per style
- Contact-sheet layout
- Final 1080p export
- Final 1080×1920 export
- Loudness and true peak
- Caption-safe-area checks

No project with real or personal media should be the permanent test fixture. Use generated or licensed short fixtures.

## 13. Implementation phases

### Phase 1 — Stabilize

- Add `project.json` and JSON schemas.
- Add project/engine routing.
- Align Python and FFmpeg setup documentation.
- Standardize loudness policy.
- Add project/engine validation commands.
- Unify temporary and cache locations.

### Phase 2 — Timeline correctness

- Replace range-only edit logic with source/output mapping.
- Make `edits.json` approval operations.
- Remap words, captions, beats and sound automatically.
- Make all script time values distinguish source time from output time.

### Phase 3 — Graphics contracts

- Split beat plans from JavaScript implementations.
- Create reusable components.
- Add HTML/CSS and SVG render adapters.
- Add layout and face-safe validation.
- Add visual QA with stills/contact sheets.

### Phase 4 — Review product

- Build a local timeline and approval UI.
- Support cut, beat, caption and asset comments.
- Add project status and version history.
- Support one-click rerender of changed components.

### Phase 5 — Premium automation

- Agent-specific director/editor/QA roles.
- Reference-image style extraction.
- Asset search and license management.
- Incremental rendering.
- Batch delivery and preset export.
- Optional cloud or distributed workers.

## 14. Immediate next implementation

Build these first:

1. `tools/kit.py new-project`
2. `tools/kit.py validate-project PROJECT`
3. `tools/kit.py doctor`
4. `core/timeline.py`
5. Shared `project.schema.json`
6. Shared `beat.schema.json`
7. Shared `edit.schema.json`
8. A 10-second generated test video fixture

The first milestone should prove:

```text
create project
→ transcribe
→ propose cuts
→ approve cuts
→ remap timeline
→ create beats
→ validate layout
→ render preview
→ run QA
→ deliver
```

If that chain is reliable, the kit has become a proper platform rather than a collection of impressive scripts.
