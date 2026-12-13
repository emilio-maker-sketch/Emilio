# AncientMysteries (Ancient World Files): permanent production standard

This repository produces the documentaries for the AncientMysteries YouTube channel.
**Every video (new, re-edited or improved, long or short) follows the standard below. No exceptions.**

Before any work on a video, load the project skill **`ancientmysteries-production`** (`.claude/skills/ancientmysteries-production/SKILL.md`) and follow it step by step.

## The standard in one page
1. **Editing style:** cinematic and immersive, never a slideshow.
   - It is modelled on the two "Um Documentário" (Documentario) references: https://youtu.be/TWRBYSRcHu4 and https://youtu.be/ZVgiR9yIcGo.
   - See `production/STYLE_GUIDE.md` and `production/REFERENCE_ANALYSIS.md`. Never revert to the old basic editing.
2. **Pre-production before any editing:**
   - Read the whole approved script and analyse it sentence by sentence.
   - List the people, places, events and dates in it, and research how each should look.
   - Write the narration-to-visual plan (`production/PREPRO_TEMPLATE.md`), choosing the tools, the music, the atmosphere and the effects.
3. **Visuals match the words**, sentence by sentence, using:
   - moving footage, reconstructions, establishing shots and animated maps
   - motion graphics, timelines, close-ups and reveals, and 2.5D parallax
   - deliberate transitions.

   Never use an irrelevant picture because it looks good.
4. **Historical accuracy is non-negotiable.** Verify periods, places, architecture, clothing, dates, people, map borders and routes, and every label.
   - Never invent facts. Never show a reconstruction as an archival photo.
   - Never put "AI-generated" or similar labels on screen; disclose reconstructions in the description instead.
5. **Best tool per task.** Consider Higgsfield, OpenMontage playbooks, Remotion, mapcast, FFmpeg, the local engine (engine2/docgfx/docstyle) and any newer tool.
   - Investigate new tools when they would materially improve quality.
   - Do not use a tool just because it is installed.
6. **Credit budget:**
   - No daily credit limit (owner, 13 Dec 2026). Stay within the per-film budget the owner sets (e.g. Helike 60, Alexander's death 80 Higgsfield credits).
   - Spend on the scenes that matter.
   - Log every spend per provider in `production/<film>/build/credits_log.json`.
   - Never exceed a budget or incur charges without permission.
7. **Approved narration is locked.**
   - Once the owner approves a script or a voiceover, never rewrite, shorten, paraphrase, reorder or regenerate it.
   - Build the edit around it.
   - If a factual error is found in approved narration, report it to the owner and do not change it yourself.
8. **Four QC passes on every film:**
   1. historical accuracy
   2. narration sync
   3. cinematic quality
   4. watching the actual final render

   Fix, re-render, re-check. Rules: `production/QC_RULES.md`; checklist: `production/RENDER_CHECKLIST.md`; tool: `production/tools/final_check.py`.
9. **Scorecard** (`production/SCORECARD.md`) after every film, with evidence from the render for each category. Below target means fix, re-render, re-score. Never inflate a score.
10. **Continuous improvement.** After every film, add what worked, what was weak and the recurring mistakes to `production/LESSONS.md`, and fold the fixes into the skill and tools before the next film. Keep the visual identity unless there is a good reason to change it.

## Standing owner rules
- Commit and push regularly to the working branch; no pull request unless asked. Final mp4s go via Git LFS in `delivery/<film>/`.
- Never put the owner's email or personal details in requests to outside services.
- Do not delete other productions' files without asking. Never run `rm` with unguarded shell variables.
- Keep Claude usage efficient: batch work and keep progress updates short.
- At the end of every project, report the QC passes completed, what was corrected, the scorecard, and whether the final render meets the standard.
