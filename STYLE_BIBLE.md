## OVERRIDE: CINEMATIC STORY FLOW (HIGHEST PRIORITY)
- For narrative, emotional, or real-life story Shorts, NEVER interrupt the scene with jarring literal props just because a word appears in the voiceover (e.g., NO giant calendar stuck on a bike for "har saal", NO random dark-room passbook cutaway for "pension").
- Use **Cinematic Story Flow**: continuous believable 3D scenes, natural acting, smooth camera moves (dolly-in, 3/4 orbit, whip-pan between real story locations), and props ONLY when organic to the character's physical action.
- Lighting shifts (`morning`, `night_fog`, `golden_hour`, `conflict_dark`) must follow real story time/location changes — NEVER flash `conflict_dark` mid-day for 1 second.
- Reserve literal infographic/prop cutaways (`chalkboard_math`, `balance_scale`, `flip_calendar`) strictly for business/finance explainer Shorts.

# Production rules for every new story

Use the Tinku Car Makeup / 36-reference Gold Standard for every `brief.md` and
`scene.py`. The eight narrative beats describe the plot. Each can contain many
visual beats. Keep the recording and its word times fixed.

## RULE #0 — Mandatory 1-to-1 literal voiceover-to-visual sync

Read every word in `words.json`. Map every one or two spoken phrases to a distinct
literal action, prop close-up or transition at the exact cue time. Split whenever
the idea changes. A wide view that continues through a new idea is forbidden.
Key the action to the timestamp and inspect the nearest frame at 30 fps.

| Spoken cue | Required picture in this example |
| --- | --- |
| cigarette ki badbu | A cartoon green stink cloud curls inside the car. |
| chai ke daag | Cut close to exactly three brown cup rings on the upholstery. |
| dashboard par dhool | Push into dusty dashboard glass with a crisp Hindi label. |
| 2 second me band | A physical stopwatch ticks in tenths from 0.1 s to 2.0 s. Slam the door on the final tick. |

## RULE #1 — Scroll-stopping hook, 0.0–10.0 s

Start at 0.0 s on an extreme macro curiosity prop, even when narration starts
later. Deliver 6–8 distinct visual beats or cuts before 10.0 s. Reveal something
new each time. A repeated angle or an unrelated blink does not count.

## RULE #2 — Pacing and zero static camera

- For a 75–85 s business story or explainer, plan 45–60 beats and average
  1.2–1.8 s per shot. **Hard cap — no static hold longer than 2.5 s.**
- For a parable, deliver 6–7 opening cuts in the first 10 s. Average 2.0–3.0 s
  in the middle with continuous camera motion.
- Every beat needs camera motion or live prop animation. Use `push_in`, `orbit`,
  a 0.25–0.40 s `whip_pan`, a vertical `cutaway_pan` or an ending `crane_up`.
  A locked camera requires a visibly moving story prop. Carry the movement
  through the beat, including any silent lead or tail.

## RULE #3 — Three layers of lived-in Indian depth

Stage all three layers in every scene and plan parallax through them.

1. Frame the foreground with a railing, steam, awning, counter, pet or bird.
2. In the middle give the hero a dark toon outline, changing expression, soft
   ground contact shadow and an interactive prop.
3. Behind them place weathered plaster or tile, crisp Devanagari and English
   signs, and details such as overhead wires, a ceiling fan or city blocks.

Plant 2–3 subtle Indian visual jokes per video. A chai stall cat guarding the
“No credit” ledger is one possibility. Record their times in the brief.

## RULE #4 — Diegetic props

All numbers, timelines, risks and comparisons must be physical 3D objects.
Plain text cards are forbidden. Use `chalkboard_math`, `balance_scale`,
`flip_calendar`, `wireframe_hologram`, `stopwatch_timer`, `sticky_note_label`,
`stamp_slam`, `cutaway_building` or `before_after_clean`. Put a label on the
object it describes. Make the comparison legible on mute.

## RULE #5 — Three-act lighting arc

Change both sky and key light. Stage Act 1 in crisp morning daylight
(`morning`), Act 2 under dark overcast, rainy night or harsh red warning
light (`conflict_dark`), and Act 3 in warm sunset or festive light
(`golden_hour`). Set the presets on the shots in this order.

## Required handoff and pre-render check

Start `brief.md` with `Format: business`, `Format: explainer` or `Format: parable`.
Use this exact Markdown header for the full cue table. These times are illustrative.
Replace them with actual seconds from the recording.

| Start | Voice | Visual | Motion |
| --- | --- | --- | --- |
| 0.000 | cigarette ki badbu | Extreme macro of green fumes curling from the car vent | push_in |
| 1.420 | chai ke daag | Three brown cup rings fill the frame | orbit |
| 2.900 | dashboard par dhool | Finger cuts a line through dust below धूल | prop: finger wipes glass |
| 4.370 | 2 second me band | Stopwatch snaps to 2.0 and the door slams | prop: hand ticks and door swings |

- Copy each spoken word exactly once, in order, across Voice cells. Start each
  spoken row at its first word's `s` minus `scene.audio_start`. Use `-` for a
  silent visual beat. Begin at zero. Each beat ends at the next start or scene
  end. Give every row its own visible action. Describe live prop motion with
  `prop: <specific action>`. Use actual moving camera keys for camera moves.
- List depth layers, jokes, act boundaries, counts, average shot length, the
  hardest shot and its visual success test below the table. Implement the
  timed actions and full shot schedule in `scene.py`. A beat may begin mid-shot.
- From the repo root run `python3 scripts/audit_story.py stories/<story_name>`
  before every still or video render. Use trusted story code only. Fix the
  checklist and rerun. The audit floor of 40 beats above 65 s for business
  stories and explainers never replaces the stricter creative targets above.
- Review each cue at the preceding, nearest and following frames with audio,
  then on mute. Verify literal action, shot size, prop count, readable labels,
  parallax, planted feet, expression, lighting and the first ten seconds.
  Record the timestamp, mismatch, correction and repeatable test for every
  miss in the brief. Recheck the same frames and the full draft before approval.
