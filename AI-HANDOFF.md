# AI handoff · Mridul Barman Video Kit

Read this file when working in the shared video workspace. Paths in this document start at the outer workspace unless stated otherwise.

## Find the work

1. Read [the kit rules](Mridul-Video-Kit/AGENTS.md). For an existing film, read its `PROJECT.md` and `AGENTS.md`, then the requested revision's plan, notes and feedback. Inspect the actual files where the notes are stale or incomplete.
2. Use [the master skill](Mridul-Video-Kit/skills/mridul-video-kit/SKILL.md) to select one workflow and relevant specialists. Use [Mridul Barman's direction](Mridul-Video-Kit/docs/MRIDUL-BARMAN-DIRECTION.md) for picture, type and motion.
3. Identify the requested stage. A review reports timecoded findings. A plan describes what to build. An edit request proceeds through the requested edit, render and checks. A kit maintenance request works in the inner kit folder.

## Put files in the right place

Work in `Projects/<film>` for a video and in `Mridul-Video-Kit` for reusable tooling. Copy source media from its original location and log its origin. Use the same revision from `04_Edit` through `10_QA`.

| Folder | Contents |
|---|---|
| `01_Brief` | Brief, reference observations, transcript, word timings and scene plan |
| `02_Originals` | Source copies |
| `03_Assets` | Production artwork, fonts, models, effects and credits |
| `04_Edit/vNNN` | Editable scene files, timeline and renderer settings |
| `05_Audio/vNNN` | Stems, cue sheet and mix |
| `06_Captions/vNNN` | Editable subtitle files |
| `07_Previews/vNNN` | Style frames, short motion proofs and review cuts |
| `08_Renders/vNNN` | Intermediate files and candidate masters |
| `09_Delivery/vNNN` | Checked master and agreed handoff files |
| `10_QA/vNNN` | Verification, timestamped findings and unresolved checks |

## Make decisions in this order

- Follow Mridul's request for the current job, then the applicable project settings and accepted feedback. Preserve existing revisions and third-party credits.
- Use the renderer default only for settings the brief leaves open. Mridul Motion editorial defaults to 1080 × 1920 at native 24 fps. The paper preset defaults to 30 fps. Verify the final file's actual frame rate.
- Preserve the original narration and cadence unless the requested edit changes them. Use local processing. Get explicit permission before uploads, paid generation or publication.
- Study the relevant reference timecodes for framing, movement and sound. Build around the spoken cue. For a difficult shot, test a short passage at the intended playback speed before the full render.

## Finish the handoff

From the inner kit folder, use `tools/kit.py projects` to find the latest working revision and latest delivery. Use `tools/kit.py validate-project` with the project, version and expected frame rate for delivery checks. See [command examples](Mridul-Video-Kit/START-HERE.md).

Decode the master and check picture, captions and audio. Inspect fast transitions and review playback when possible. Log what you verified and any checks still open. Record the current version, editable path, master path and rebuild steps in `PROJECT.md`. In the reply, link to the result and state the next decision only if one is needed.

## Copy this prompt into another AI

> Read AI-HANDOFF.md in my workspace and follow its links. My task is [describe the job]. Work on [film and revision, or source file]. The output I want is [plan, review, editable project, or master]. Use [any format or creative requirements]. Report the files you produced and the checks you completed.
