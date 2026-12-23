Format: parable

# Meel patthar • A new hat

| Start | Voice | Visual | Motion |
| --- | --- | --- | --- |
| 0.000 | - | Extreme macro of a glossy yellow splat hanging off the green direction board’s rim | push_in |
| 0.155 | Wo | Clear the board to find Dadaji bent over his brush beyond the post | orbit |
| 0.421 | bewakoofon ki tarah | Come close as he peers down through slipping round spectacles and critically rolls the loaded brush | push_in |
| 1.350 | har saal | The bicycle’s little ring-bound calendar turns a whole year on saal | prop: the old leaf flips over its brass binding |
| 2.080 | apni pension se | Follow the gamcha stripe to his pension passbook and a yellow drip sliding down the open tin | cutaway_pan |
| 2.867 | sadak kinare ke | Trace the highway edge past the bilingual route board to his bare feet, bicycle and paint tins on the dusty verge | orbit |
| 3.785 | pattharon ki | Climb the battered concrete face past नगर, 12 and कि.मी. to the brush sweeping the cap | crane_up |
| 4.296 | topi rangta raha. | Frame his eyes and the rounded hat together as the last grey patch disappears, the brush lifts and he smiles | orbit |

## Recording and cuts

Dadaji is the sole visible actor. Keep the supplied 48 kHz stereo recording at its original speed and offset zero. The engine reads the identical voice.mp3 copy. The decoded audio spans 5.270 s. At 30 fps the 158 frames span 5.2667 s, ending in room tone. Preview on Colab is 1080 × 1920. All 17 word starts come from listening to slowed sections and inspecting the waveform and spectrogram. The last word releases around 4.960 s. Keep the breath of movement after it.

Eight picture beats across seven shots, six cuts, mean shot length 0.752 s. The first two cues share one moving shot. Zero-based cut frames follow the engine’s nearest-frame rule.

| Frames | Shot | Sky and key | Staging |
| --- | --- | --- | --- |
| 0–12 | splash | morning | Push tight, then slide around the sign edge on Wo at frame 5. |
| 13–39 | inspection | morning | Track his eyes on bewakoofon, the bristles on ki at 0.978 and the wrist turn on tarah at 1.107. |
| 40–61 | year | morning | A small arc past the cycle bars catches the turn on saal at 1.616. |
| 62–85 | pension | conflict_dark | Under the cooler shadow, drop from his cloth on apni to the physical passbook label on pension at 2.441 and the tin on se at 2.752. |
| 86–113 | verge | golden_hour | Follow the worn asphalt line at sadak, cross to the shoulder on kinare at 3.286, and land beside the stone on ke at 3.640. |
| 114–128 | stone | golden_hour | Rise from the number to the paint line. Catch the wrist reversing on ki at 4.129. |
| 129–157 | crown | golden_hour | Arc closer across the final stroke and ease up with his chin. |

## Hardest shot • crown

Start at **topi, 4.296 s, frame 129** in three-quarter view. Keep his face upper left and the dome lower right, with the brush crossing the space between. The tip is the focus. Preserve space below the action for captions around 68.5% of image height.

At **rangta, 4.515 s, frame 135**, move closer around his working hand. His pupils follow the bristle edge as the wet #F5C518 stripe advances over the old finish. At **raha., 4.774 s, frame 143**, cross the end of the stroke. Let the bristles spring free, the highlight travel over the paint and his cheeks rise beneath his glasses. Finish on **frame 157, 5.233 s** with the brush clear of the cap, his white moustache lifting over a visible smile and a little motion left in the scarf.

**Visible test** — On mute, track the last patch of grey from frame 129 to 143. It should disappear directly under the moving bristles while the eyes and brush stay visible, followed by a clear air gap and a smile at frame 157.

## Depth and visual jokes

Use the near signpost, wheel spokes, tin lip and brush handle to frame successive views. In the middle, plant Dadaji on the dusty shoulder with contact shadows, articulated sleeves and fingers, striped gamcha and ink contours against the stone. Behind him, stagger the road markings, bilingual शहर / SHEHAR 12 km and गाँव / GAON 3 km board, plaster and brick houses, wooden shutters, khaprel tiles, wires, trees and clouds. Let nearby edges travel faster than the roofs.

At 0.000 the sign has already got a dab of the same yellow “hat.” At 1.350 his humble roadster carries its own miniature office calendar.

## Review log and approval

Story and camera brief approved. All seven shots and three lighting acts were staged before the crown test. Approval of the moving shot remains pending. Run the standalone audit before every render. Keep Codespace testing to a draft-size still and reserve the 1080p preview for Colab.

The caption check found that 1.350 s sits exactly between frames 40 and 41. The shot rounds to 40 and the caption appears on 41. Keep both at the measured time and recheck frames 39–42. All 17 caption onsets fall within half a frame.

Pending picture review with audio and on mute. Compare each cue frame and both neighbors where available, beginning at 0, 5, 13, 40, 62, 86, 114 and 129. Also inspect 48, 73, 83, 99, 109, 124, 135, 143 and the last frame. Check sign clarity, count and placement of props, depth, foot contact, paint coverage, facial acting, lighting changes and caption clearance. Log any miss with its time, fix and repeatable comparison here before approving the draft.


### Codespace smoke review

Reviewed one frame number, **135** (4.500 s, nearest frame to rangta), at 540 × 960 on Mesa llvmpipe. Repeated the same still after corrections. The final still is in `out/frame-00135.png`. No video or full-resolution preview was rendered.

| Time | Finding | Correction and regression check |
| --- | --- | --- |
| 0.000–0.421 | The opening slide had an isolated jerk peak of 7.60%. | Increased spline smoothing and recentered the opening paint dab. The final peak is 1.78%, below 5%. The dab projects to (361, 487) at draft size on frame 0. |
| 0.421–1.350 | The brush entered the caption area during inspection. | Lowered the camera target. The tip projects to y = 584 and 566 on frames 13 and 39, above the caption center at 658. |
| 2.867–3.286 | The left edge of the sign projected outside the portrait crop. | Widened the verge lens and shifted the aim left. At frames 86, 94 and 99 the sign spans x = 63–317, 49–324 and 24–316 in a 540 px image. Check actual small type in motion on Colab. |
| 4.500 | The brush covered the moustache and the unpainted concrete looked purple. | Raised the upper body, adjusted wrist pitch and added neutral fill to the marker. The repeated still shows both eyes, the white moustache, the grip and the yellow-to-grey boundary. |
| 4.500 | The rangta caption overlapped नगर. | Moved the lettering lower on the slab and added two reflectors. All three lines read below the caption in the repeated still. |
| 4.774–5.233 | Check for a hidden smile or brush recontact. | Geometry rays reach the mouth on frames 143 and 157. The tip pulls away from the cap after 4.774 s. Verify the smile, glint and lift in playback. |

The engine audit passed all seven checks. Both renderer initialization and frame readback returned GL_NO_ERROR. Across 158 frames, the greatest measured heel or toe drift was below 0.00003 px at preview size. The largest isolated rotation step was 0.042° or less. All 14 repository tests passed. Projection and contact measurements cover geometry only. The audio and mute picture review, rim and head checks, and final motion approval remain for Colab.
