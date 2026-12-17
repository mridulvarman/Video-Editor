---
name: mridul-video-kit
description: Coordinate Mridul Barman's video kit for planning, editing, animation, captions, sound, review and delivery. Select a renderer and load the relevant specialist skills for each task.
---

# Mridul Barman Video Kit

Read the kit's ../../AGENTS.md, the current project's AGENTS.md and PROJECT.md when present, and ../../docs/MRIDUL-BARMAN-DIRECTION.md. Use ../../shared/routes.json to pick a renderer and ../../docs/SKILLS.md to find optional specialist skills. Resolve links inside each specialist guide from its own directory.

## Select one workflow

- Voice-led vertical short. Use mridul-motion. Editorial defaults to native 24 fps. Paper defaults to 30 fps.
- Talking-head cuts with graphics. Use ai-video-editor. Choose editor-v1 when the brief calls for a documentary reconstruction.
- One cinematic Blender shot. Use cinema-skill for its shot workflow and mridul-blender-shots for camera, timing and lighting guidance. For a Three.js shot, select only the modules needed.
- Code-driven React video. Use Remotion when selected for the brief or already used by the project. Use HyperFrames for an existing HyperFrames composition or a brief that selects it.
- Pacing review. Use editing-rhythm and cinematic-storytelling. Add retention-editing when the brief asks for retention, hooks or a platform-specific pacing pass.
- Pure procedural vertical poetry. Use paper-thread when selected for the brief.

## Resolve conflicts before editing

Follow the user's current instructions, then the applicable project requirements and confirmed delivery settings. Where the brief leaves a choice open, use the selected renderer's defaults. For an existing revision, verify its actual settings before changing them. Apply specialist skills within their scope. Typography and captions guide text, animation guides movement, and QA checks the resulting export. A specialist preset supplies defaults only where the selected workflow and delivery settings permit them.

Record the chosen renderer, preset, frame rate, dimensions, source, caption treatment and delivery target in the version's notes. If two guides suggest different defaults, use the one that matches those settings. When two equally applicable settings conflict, use the approved source or latest explicit project decision and record the resolution.

## Work through the requested stage

1. Inspect the source and choose the intended version. For creative direction, use the shot plan and mridul-motion-direction. Load mridul-design and no-ai-slop for visual or copy review.
2. For a difficult move, make a short test at the intended frame rate. Check the action, landing and hold at delivery size, with sound and muted when playback is available.
3. Render the requested revision. Apply sound-design, caption-design and captions-overlay only where relevant. Keep cue timing linked to the edit.
4. Use video-qa and the kit's validation command for delivery. Report actual checks and anything still pending. Stop at the requested stage when the brief asks for planning or review only.
