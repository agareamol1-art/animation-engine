Format: parable

# Meel Patthar • 158 frames at 30 fps

| Start | Voice | Visual | Motion |
| --- | --- | --- | --- |
| 0.000 | - | Extreme macro of a yellow bead clinging to the green road sign | push_in |
| 0.158 | Wo | Reveal the two directions and Dadaji beyond the sign | push_in |
| 0.422 | bewakoofon ki tarah | Slip past the green edge as he raises a loaded brush for a solemn inspection | push_in |
| 1.350 | har saal | On the old bicycle a bound calendar turns from 2024 to 2025 on saal | prop: the paper pivots up around the binder rings |
| 2.104 | apni pension se | Move down to his passbook beside the paint tins and dripping pail, close on पेंशन and PENSION | push_in |
| 2.869 | sadak | Track along the worn white edge stripe on the asphalt toward the painter | push_in |
| 3.288 | kinare ke | Cut across the shoulder, place his feet between the cycle and the marker | orbit |
| 3.783 | pattharon ki | Close on नगर and the distance, follow the brush up toward the unpainted concrete | push_in |
| 4.296 | topi | Three-quarter view of Dadaji setting the bristles at the left spring of the crown | orbit |
| 4.523 | rangta | Glossy yellow sweeps across the arch behind the bristles | prop: brush crosses right and pulls a wet edge across the cap |
| 4.775 | raha. | Return stroke fills the lower strip, brush lifts and Dadaji smiles proudly | prop: hand reverses and lifts clear while wet paint beads descend |

The recording decodes to 252,960 stereo samples per channel at 48 kHz. Voice start stays at zero. Word times are hand-aligned against the decoded spectrogram and checked by slowed phrase playback. Lead-in and room tone stay in place. Caption timing follows the same 17 words. At 30 fps the 5.270 s timeline rounds to 158 frames, f0–157.

## Direction

The eight story beats expand into eleven visual cues. Nine moving shots average 0.585 s, with eight cuts. Morning starts on the sign at zero. A short conflict_dark insert at 2.104 s puts the cost of the paint in shadow. Golden_hour starts on the highway at 2.869 s and carries through the last frame. All labels are on objects.

Layer the sign edge and paint bead against Dadaji with the village beyond. On the bicycle use the rings, paper and spoked wheel in front of plaster walls. Over the money use a tin rim, book and dusty ground with wheel behind. In the wide views use the stripe and pail, his planted stick legs and brush, then wires, houses and trees. Close on the near bristles and stone, round glasses and moustache, with the village receding behind. Two small jokes are the direction sign accidentally getting a sample at 0.000 and a miniature nimbu-mirchi charm protecting a bicycle calendar at 1.350.

## Hardest shot • cap

Start the approach on pattharon (3.783) with the stone lettering large. Follow the brush on ki (4.132). Cut to a three-quarter two-shot of face and bare cap on topi (4.296). On rangta (4.523) follow contact across the crest. On raha. (4.775) watch the low return stroke, then lift eyes and brush. End with the entire cap wet and a proud smile at f157. In the muted test, f129 must show an unpainted crown, f145 an advancing finish and f157 a full one. No paint should lead the bristles or cross the type. Keep the yellow pigment at #F5C518 before lighting.

## Review log

The isolated draft in `out/crown_test.mp4` is the early blocking test with a plain background. Compare the finished set in `out/draft.mp4`. All frame numbers are zero based.

| Cue | Miss in test | Fix | Regression check |
| --- | --- | --- | --- |
| 0.158–0.422 | The board covered part of the face on the way in. The right post also cut through the book. | Move the sign left, lower the lens and begin the approach farther back. Extend the first key before the cut to smooth the acceleration. | Read both destinations on f5–15. Check the head against the green edge on f15 and f21 and check the moving silhouette through f39. |
| 1.350–1.622 | The blank reverse of the page took over the upper frame. | Show more of the bicycle, turn the page more quickly and retain the rings and grip in view. | Compare 2024 on f40–45, the lift at f48–49 and 2025 on f50 and f62. |
| 2.104–2.747 | The caption and a post competed with PENSION. | Back up the camera, re-aim below the cover and reveal the different paint colours. | Read both lines at f63, f73 and f82 with the captions on. Count three small tins separately from the green pail. |
| 2.869–3.288 | A tree sat in the carriageway and the road disappeared behind the sign. | Place trunks beyond the edge stripes and start farther over the asphalt. | Track the stripe to the shoulder through f86–98. The blade of grass, bicycle and house should cross the frame at different rates. Check both feet and the drip on f99–112. |
| 3.783–4.132 | The large caption hid part of the distance. | Centre lower on the block, putting the caption on the plinth. | Inspect f113, f121 and f128 for नगर, 12 and कि.मी. together. |
| 4.296–4.775 | The first wrist path sank behind the stone. The face pointed down too steeply and the label crossed the caption band. | Raise the grip at full reach, keep the handle rigid, soften the nod and shift the camera and type. | Track glasses, grip and wet edge on f129, f136–145, f151 and f157. Look for a bare left edge before contact, a reflective crest, a second stroke, then the lifted brush and smile. |

### Review frames and sound

For every word onset compare the frame below, its predecessor and its successor. These are the corresponding centre frames in transcript order.

| Wo | bewakoofon | ki | tarah | har | saal | apni | pension | se |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 13 | 29 | 33 | 40 | 49 | 63 | 73 | 82 |

| sadak | kinare | ke | pattharon | ki | topi | rangta | raha. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 86 | 99 | 109 | 113 | 124 | 129 | 136 | 143 |

The engine rounds shot cuts to the nearest frame. Its stock captions use a 16 ms look-ahead. The calendar cuts on f40 and the word har appears on f41. The marker cuts on f113 and the word pattharon appears on f114. The same word times drive both. Do not shift the audio to change caption rounding.

The draft uses the 540 × 960 engine renderer with one shutter sample per frame for inspection. The 2 × 2 PNG uses unscaled frames, with f15 and f50 across the top and f105 and f145 below. The review movie uses only the supplied voice, encoded as AAC for MP4 playback. Copying the MP3 stream directly left 10 ms of packet padding in the duration. The AAC version measures 5.270 s with zero offset by waveform cross-correlation. For the preview, the standard engine export applies its own mix and encoding. Both MP3 files on disk must retain SHA-256 `aa9293bc9891c44edc0e3788b17817a104ffd4803d3dd74da26117bd5d669404`.

## Colab handoff

Unzip `meel_patthar_5s_colab.zip` at the engine checkout root. The archive contains only this story's inputs. The engine and bundled fonts come from the checkout. Run from that root on the T4 after checking that the renderer sees the GPU.

```bash
python3 -m engine doctor
python3 scripts/audit_story.py stories/meel_patthar_5s &&
python3 -m engine render stories/meel_patthar_5s --quality preview
```

Check the draft and contact sheet before approving the 1080 × 1920 run. No preview or final video was rendered in Codespace.

## Draft verification

- Reviewed the preceding, centre and following images for all 17 onsets against the locally decoded phrase clips, then the whole sequence of 158 images on mute. The yellow bead grows before the first word, the sign slides left, the leaf lifts to show the next year, and the money and paint are adjacent before returning to the road. The shoulder shot shows the wet bucket in front of the hero, his cycle behind him and shadow contact under the feet. He blinks at f25–27, f107–109 and f151–152. The smile reads at f153–157.
- A grid projected just inside the front semicircle measured visible yellow on 0.0% of samples at f129, 34.1% at f141, 75.1% at f148 and 94.5% at f157. For a repeat check, sample points within radius 0.47 about (0.57, 1.673, 0.762) with vertical scale 0.96. Count OpenCV HSV pixels with 15 < H < 37, S > 98 and V > 145. Check the stills as well because the bristles can hide the wet edge and the specular streak can read white.
- All draft draws returned GL_NO_ERROR. Verified the sheet against f15, f50, f105 and f145 pixel for pixel. The movie decodes to 158 frames at 30 fps. The video stream spans 5.266667 s and the audio and container span 5.270 s. The longest shot is 29 frames.
- Final engine check on the encoded draft passed head ratio 1.0424, paired rim gain +304.4%, all nine camera paths and 235 held foot samples with maximum drift 0.000019 px at the 1080 × 1920 projection. The strict story audit and all 14 repository tests passed. See `out/checks.json` and `out/feet.json`.
