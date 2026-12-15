---
name: true-story-video
description: Use when turning a documented event into a short factual video, extending a chosen cut, handing a story to an editor, or diagnosing a specific short from audience data.
---

# True Story Video

Make a short a stranger can understand, check and retell. The most valuable shot often lets the viewer make the discovery a moment before the narrator explains it.

## Match the commission

Carry forward the selected story, opening, audience and language. For a finished film, including a first cut for local review or an extension of a chosen cut, the default deliverables are **a playable master MP4 and a separate editable production ZIP** in the same folder. For that pair, read the [edit-pack specification](references/edit-pack.md) before rendering so you retain the material needed to recut. A script-only request, an audit of an existing export or an explicitly MP4-only brief has its own narrower finish.

Add a third file only when the user names **MotionHarness (帧驭)** and asks you to deliver its editable project. Follow the [MotionHarness Pro handoff](references/motionharness.md) and link the Pro `.vmg` beside the master and ZIP. A general request for editing files uses the ordinary ZIP. A question about using MotionHarness calls for an answer. If the user asks for the project alone, deliver just the project.

An open topic permits proposing leads. An approved topic goes directly to verification. A reach target belongs in the release brief as a goal.

## Build the cut

1. **Find the question in a picture.** Write the first frame, the question it raises and the final image that will answer it. For an open brief, compare a few leads on how surprising the verified detail is, what the viewer can inspect on a phone and why a particular person might pass it on. If a chosen hook makes a false premise sound true, preserve the curiosity and correct the premise in the opening beat. If it holds, retain what the user selected.
2. **Clear the pivotal evidence before building the reveal.** Open the original record. Capture the exact figure, passage or timecode, what it establishes and what remains an interpretation. For the shot that will carry the claim, record its origin, reuse terms and required credit. If the rights or file are unresolved, name a specific drawable, filmable or licensed substitute and the smaller claim it can support. Rework the spoken line and viewer test for that substitute. A viewer can locate a mark in a real scan or explain a relationship in a diagram. When the original is essential, identify the dependency and finish the parts that can proceed.
3. **Write a timed treatment.** For each change of idea, write the time range, visible action, exact spoken line, what the viewer can now infer, and the source or on-screen label it needs. Let the first payoff arrive while the opening question is still fresh. Earn a second turn only when it deepens that same question. Read the lines aloud and fit the picture to the actual read. Use the [edit-room guide](references/edit-room.md) to choose between openings, build the reveal or assemble the media.
4. **Render to the requested finish.** Choose the editor or rendering tools that can use the available sources faithfully. Give the evidence the largest readable part of the frame. Label a reconstruction when it first appears. Align spoken names, figures, graphic changes and caption times after recording the voice. If direct rendering genuinely cannot run, deliver the completed edit materials and identify the missing capability and the exact remaining render step.
5. **Review the exported film.** Decode the complete file. Watch the opening muted at phone size, listen to the voice on its own, and inspect the exact frame where the evidence pays off. Check the target object, units, qualifiers, image credit and final caption against the record. Re-export any correction and check that new file. With Python and FFmpeg, the [media checker](scripts/review_cut.py) can verify decodability, picture timing, audio and SRT boundaries and extract review frames. See the [edit-room guide](references/edit-room.md) for the command. It leaves judgments about the story and picture to the reviewer.

## Deliver and learn

When the brief includes both the master and the production ZIP, explicitly or by default, link them separately. Open the master, unpack the delivered ZIP in a fresh directory and rebuild a viewing copy using only its contents. Change a subtitle or mute a stem to verify a real edit. Use the [pair checker](scripts/check_edit_pack.py) and the [handoff test](references/edit-pack.md#test-the-delivered-pair).

If a tool or source is unavailable, deliver the usable files and name the exact missing piece. Mark a partial handoff as partial. For a text-only commission, hand over the requested script or shot treatment. A local delivery ends with the files available for the user's review.

For an audience test, a large reach target or an actual post, use the [audience and release guide](references/audience.md). Distinguish measured outcomes, editorial hypotheses and targets. Test a single change that a specific observation could justify. Carry the decision and the evidence for it into the next cut.

The [worked Parkes record](assets/parkes.cut.json) joins real sources, shots and export expectations from an 85.12-second film. Its numbers belong to that film. [Chinese prompts for other agents](START-HERE.zh-CN.md) also work in a chat without skill discovery.
