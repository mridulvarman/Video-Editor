# What to improve next

Use the [skill directory](SKILLS.md) for the installed Remotion guides and the Mridul Barman motion, Blender and Resolve workflows. Launch those workflows for matching projects. OpenTimelineIO remains optional. The current Windows Python 3.14 environment fell back to a source build and could not find a compatible C/C++ toolchain. The existing conform command still works.

Start creative work with [Mridul Barman’s visual direction](MRIDUL-BARMAN-DIRECTION.md). The [shot plan](SHOT-PLAN.md) records reference observations and a motion test. Use `tools/conform.py` to prepare retained source ranges and move captions, overlays and sound cues onto the edited timeline before rendering. Existing renderers still need adapters to consume its output.

## What the audit found

The kit has 41 skills, six workflow routes and seven AI Video Editor styles. The main risk is carrying decisions from the brief through the render. ABC has an editable v005 folder and a delivered v004. The largest folder number alone cannot identify the film to send.

The browser editor's player.js uses a 1280 by 720 coordinate system. page.html fixes a 16:9 preview. hidpi.js scales that coordinate system while retaining its proportions. A bigger canvas alone will still give a landscape composition. Use Mridul Motion editorial for vertical work today. Keep the seven landscape styles working while developing a portrait layout.

The ABC v004 film imports Three.js from v002. That makes an isolated v004 archive incomplete. Preserve the earlier versions. For new edits, record shared dependencies in a lockfile and test restoring a copy in a clean folder before archiving.

## Next three films

1. **Build a reference library on the next edit.** Save six timecoded observations in 01_Brief/References. Record framing, action, sound, cut timing and what you will change. Keep inspiration separate from licensed media. Pick one visual device to recur only when its meaning changes. For example, a red mark first directs attention, then reveals who directed it.
2. **Test the hardest motion on the second edit.** Choose a 10–15 second passage containing speech, a fast move and a hold. Render at native 24 fps for editorial. Compare muted and sound-on playback at phone size. If a viewer cannot name the intended subject, change the crop or timing before adding effects. Record one rejected alternative and the reason.
3. **Turn the best decisions into reusable tests on the third edit.** Save three approved stills, the matching frame numbers, a brief audio excerpt and the reproduction command. Test a new renderer against these before adopting it. Preserve the storytelling decisions and vary the scene design.

## Engineering priorities

Try the two-second cut with `.\.venv\Scripts\python.exe tools\conform.py tests\fixtures\conform.json` from the kit folder. The second caption segment starts at 3.5 seconds, the overlay splits at the cut, and the sound inside the removed interval disappears.

| Order | Work | Proof of completion |
|---|---|---|
| 1 | Make the timeline utility drive one real edit | Remove a two-second pause. All following captions, overlays and sounds land within one frame of their new cues. |
| 2 | Build a local side-by-side review page | Open two revisions at the same timecode, toggle captions, write notes to the correct 10_QA folder. |
| 3 | Add portrait layout to one browser style | Update player, preview, renderer and style coordinates together. Test long titles and subject framing at 1080 by 1920 and 1920 by 1080. |
| 4 | Extend delivery checks | Decode the whole file. Check audio drift, true peak, loudness, caption speed, missing credit rows and black frames. Flag exceptions for human review. |
| 5 | Make renders portable | Pin tested dependencies, store input hashes and renderer settings, and rebuild a 10-second clip without another version's folder. |

## Using stronger AI selectively

Use the strongest available reasoning model for a difficult creative decision after the local checks have narrowed it down. Start with a transcript excerpt and the shot plan. Keep media local unless explicitly authorized. Model selection and paid inference are separate from the kit commands.

Suggested review prompt

> Compare this sequence with the reference observations. Identify three timecoded failures of framing, motion or meaning. Explain what the viewer sees, give one specific change per failure and state how to test it in a short proof. Preserve the original words and pacing. Flag anything you cannot judge from stills.

Judge improvements by evidence. Track caption counts under one second, repeated compositions without a story reason, failed exports and revisions needed before approval. A score alone cannot explain what to change.
