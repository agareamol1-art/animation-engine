# Story production in this repository

Before planning, writing, revising or rendering any story, read the complete root
[STYLE_BIBLE.md](STYLE_BIBLE.md) and follow Rules #0–#5. Apply it even when using
an installed animation-engine skill, a copied example or an existing template.
Use the repository's animation-engine skill for the story workflow.

1. Lock the recording and validate `words.json`. Build the full timed cue table in
   `brief.md` before scene code. Keep the hardest-shot test and approval steps.
2. Stage the full camera and lighting schedule in `scene.py` before the first test.
   Build the hardest shot first. Keep every cue tied to the exact spoken words.
3. Before any still or video render run `python3 scripts/audit_story.py stories/<story_name>`.
   Fix every failure and rerun. Never change voice timing or invent motion declarations
   to pass. The CLI also runs this check for new stories.
4. Review visual meaning, depth, hooks and motion at the cue frames as required by the
   bible. Record mismatches, fixes and regression checks in the brief. A passing audit
   alone cannot establish literal visual sync or audience retention.
