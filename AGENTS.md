# MyRabbit — Shared Working Context

This file is the shared source of truth for ChatGPT, Codex, and any other coding agent working on this repository.

## Project Goal
Build a polished desktop pet as a serious one-time personal project. Do not reduce the scope to a minimal placeholder animation merely to finish faster. Quality, consistency, and maintainability matter.

## Current Priority
The current work is the character-art and asset-production pipeline, especially reusable body parts and animation-ready components.

## Working Principles
1. Preserve the approved character design and proportions.
2. Prefer reusable, composable parts over repeatedly redrawing the full character.
3. Keep canvas size, alignment, pivot points, layer order, naming, and transparency consistent.
4. Do not silently simplify the intended quality level.
5. Avoid regenerating already approved assets unless there is a specific defect.
6. Before creating new assets, inspect existing files and reuse established dimensions, anchors, and naming.
7. Record important decisions in this file or a dedicated document under `docs/` so later agents do not repeat the same discussion.
8. Read `docs/INTERACTION_ROADMAP.md` before producing new animation art. New
   assets must support a recorded interaction or be explicitly approved as a
   new behavior.
9. On Windows, launch PySide desktop previews with the virtual environment's
   `pythonw.exe`, never `python.exe`. The latter creates an unwanted black
   console window beside the transparent desktop pet.

## Agent Handoff Protocol
At the end of any substantial work session, update the `Current State` section below with:
- what was completed;
- which files were added or changed;
- what is currently broken or uncertain;
- the exact next recommended step;
- any design decisions that must not be revisited without a reason.

When starting work, read this file first, then inspect the repository before proposing a new approach.

## Current State
- The first static desktop-pet renderer and modular character-pack loader are working.
- Approved front, side-lying, three-quarter, mirrored three-quarter, and rear pose assets exist.
- Six full-head three-quarter expressions are available for special static states where mouse tracking is disabled.
- `body_hold_props_v6.png` is the current approved prop-holding body: upright torso, three-digit front paws, round near-ground belly, complete hind-paw pads, ground-level thigh tufts, and safe lower canvas padding.
- The prop-holding neutral composition uses an 800×900 canvas, body at `(175, 338)` with width `500`, and full head at `(155, 90)` with width `560`.
- Envelope, coffee mug, heart pillow, mint Christmas bauble, pink-purple glass Christmas bauble, and carrot prop assets have been prepared with transparency.
- All six props now have paw-over-object compositions. General props use a
  left hand extracted from the approved body and a dedicated short right
  forearm. The heart pillow has palm-only overlays, and the carrot has its own
  one-pixel/eight-pixel vertical offsets. These placements are provisionally
  accepted and recorded in `docs/ASSET_SPEC.md`.
- The owner wants a complete, high-quality result and does not want the project reduced to a shortcut MVP.
- The approved strict-side seated pose is
  `characters/companion_v1/poses/side_full_sit_neutral.json`. It uses the
  chubby warm-color body and medium-ear warm-color bound head. Its scale,
  ground line, head placement, and palette were calibrated directly beside
  the approved front desktop pet.
- The intended multi-monitor, window-platform, locomotion, falling, grabbing,
  peeking, autonomous prop, view, ear-animation, and asset-budget decisions are
  recorded in `docs/INTERACTION_ROADMAP.md`.
- The first strict-side jump cycle is now usable and owner-approved. It has
  anticipation, takeoff, airborne extension, airborne descent/tuck, compressed
  landing, and the existing seated recovery pose. Body assets live under
  `assets/parts/companion_v1/animations/side_jump/`; preview pose JSON files
  are `characters/companion_v1/poses/side_jump_01_...` through
  `side_jump_05_...`.
- `desktop_pet/jump_preview.py` plays the six-stage cycle in a transparent,
  draggable, always-on-top desktop window. The current test timing is accepted
  as a useful first version.
- Character parts now accept an optional `rotation_degrees` JSON property.
  The jump uses the same approved bound side head at small per-frame angles
  (roughly 1.5–3.5 degrees). This added substantially more life without new
  head art and passed the existing character-renderer tests.
- Fast transition seams and minor differences in the ground-level calf tuft
  are explicitly non-blocking for this personal project. Do not spend image
  generations correcting them unless they become visible at playback speed.
- The original independently generated small-trot frames had near/far-leg
  identity swaps and must not be reused as an animation. The replacement v2
  cycle was generated as one 3×2 sheet against
  `outputs/side_trot_gait_identity_guide.png`, then split into six
  `*_v2_cycle.png` bodies. This keeps one shared design and substantially
  improves four-leg continuity. Corresponding pose JSON files share the
  approved bound side head and an 800×900 canvas.
- `desktop_pet/trot_preview.py` plays the full cycle in place or with
  `--patrol`. Right-click closes it. Visual QA artifacts are
  `outputs/side_trot_cycle_v1.gif` and
  `outputs/side_trot_cycle_v1_contact_sheet.png`.
- The owner chose to stop further trot-body color calibration. Do not reopen
  that discussion unless a concrete animation defect requires it; prioritize
  motion continuity.
- The approved replacement small-trot cycle now uses six modular rig frames
  generated by `tools/build_side_trot.py`. It has a 900×900 safety canvas, the
  approved strict-side head, softened near-leg attachment rims, and rear legs
  tucked upward into the torso to share the front-paw ground line.
- `desktop_pet/autonomous.py` is the first complete behavior loop: strict-side
  sitting idle, autonomous mirrored trotting, screen-edge turning, stopping
  back into idle, left-drag repositioning, and right-click close.
- The owner approved the three new strict-side locomotion transition bodies:
  rise/prepare, start crouch, and stop/brace. Sources and aligned transparent
  assets live under
  `assets/parts/companion_v1/animations/side_transitions/`; reproducible
  alignment is implemented in `tools/build_side_transition_assets.py`.
- `desktop_pet/autonomous.py` now plays sit → rise → start crouch → trot and
  trot → stop brace → rise reversed → sit. Transition frames use 130 ms.
- The approved seated pose, all three transitions, and all six trot frames
  share the same visible foot ground line at `y=830`. The trot body and bound
  head are both shifted downward by 99 px in pose JSON. Do not restore the old
  `y≈731` trot placement; it visibly made the pet float.

- The complete six-stage front-facing fall is owner-approved: support lost,
  head-first fall, pre-impact tuck, first contact, maximum squash, and low
  sprawled recovery. Final assets are recorded in `docs/ASSET_SPEC.md`.
- The approved recovery frame is
  `frame_06_recovery_crown_scale_v5_connected.png`. It has one large
  three-leaf forehead crown and a separate round fluffy tail. Do not use the
  earlier small-crown, leaf-tail, or duplicate-crown revisions.
- `desktop_pet/front_fall_preview.py` plays the sequence across the full screen
  height and lands at the desktop bottom. `tools/build_front_fall_preview.py`
  generates the corresponding GIF preview.
- The fall artwork uses border-connected chroma removal through
  `tools/remove_connected_chroma.py`; broad global color-key removal made the
  pink cheeks and paw pads transparent and must not be used for these frames.
- The rear-facing vertical jump is owner-approved. It uses five new stages
  under `assets/parts/companion_v1/animations/rear_jump/` and recovers into the
  existing approved `rear_straight_v1.png`. Final filenames and constraints
  are recorded in `docs/ASSET_SPEC.md`.
- Rear jumping is screen-space vertical motion: keep the apparent character
  area constant and move the sprite only along the y-axis. The approved
  airborne frame is `frame_03_vertical_airborne_v2_connected.png`, with the
  takeoff-size body and long ears swept upward. Do not restore the earlier
  shrinking, wing-ear frame; it looked like the pet jumped into the monitor.
- `desktop_pet/rear_jump_preview.py` is the accepted transparent desktop
  preview; `tools/build_rear_jump_preview.py` builds the GIF comparison.
- The owner prefers the new fall artwork's full round front belly over the
  older modular front `body.png`, whose middle is comparatively narrow. This
  preference is recorded in `docs/ASSET_SPEC.md`. All modular front
  expressions share `body.png`, so a future revision can correct them
  together. Do not redraw the already-round prop-holding body for this issue.
- The revised strict-side lying pose is owner-approved as a usable starting
  point. Its body is
  `side_full/body_side_lie_compact_chubby_v6.png`; the assembled pose is
  `characters/companion_v1/poses/side_full_lie_neutral_short_v1.json`.
  It uses a 900x900 safety canvas so the complete tail is retained. Keep its
  compact torso length and substantial chest, belly, rump, and leg volume.
  Do not restore the earlier thin/tiny compositions or the 800px canvas that
  clipped the tail.
- Atomic-behavior milestone 5/15 must use that approved strict-side lying body
  for L01-L06. Everything under
  `assets/parts/companion_v1/lie_side/` is deprecated and forbidden for new
  previews or runtime registries. The deleted `resting_candidate_preview.py`
  incorrectly mixed those old assets into 5/15. If matching sleepy/sleeping
  strict-side heads do not exist, stop and prepare matching heads; never fall
  back to the deprecated body or a front-facing head.
- L01 and mirrored L04 are excluded from the numbered sleep subset of atomic
  milestone 5/15. The older neutral side-lie pose continues to reference v6.
- Atomic-behavior milestone 5/15 is saved and owner-approved with three states
  only. Its authoritative registry is
  `characters/companion_v1/atoms/resting/index.json`: L07 is the front compact
  chin-on-paws sleep, L08 is three-quarter relaxed sleep at normal neck
  height, and L09 is three-quarter deep sleep with the head lowered 80 px.
  L01-L06 side-lying variants are outside this milestone and are optional
  future states; their absence does not make 5/15 incomplete. The desktop QA
  app is `desktop_pet/resting_atomic_preview.py` and must be launched on
  Windows with `.venv/Scripts/pythonw.exe` to avoid a console window.
- A supplemental strict-side lying expression set is also owner-approved and
  recorded under `characters/companion_v1/atoms/side_lie/`. SL01-SL04 reuse
  the already-approved 2/15 S01-S04 full heads (neutral, closed-eye smile,
  open-mouth smile, and wow) on the compact/chubby lying body. They are useful
  pose-expression compositions but do not count as four new head artworks.
  All four use the accepted warmer/deeper
  `body_side_lie_compact_chubby_v8_warm_deep.png`, share ground line `y=830`,
  and mirror in code for right-facing states. The v7 intermediate was removed.
- The front-facing compact sleeping pose is owner-approved:
  `characters/companion_v1/poses/lie_front_sleeping_compact_v1.json`, using
  `lie_front/body_lie_front_compact_chubby_v1.png`. It has two forward paws,
  a short broad low body, ground-level outer hind-leg tufts, a separate tail,
  and the reusable modular face with sleeping bowl eyes. The final head,
  expression, and ear group is intentionally lowered so the chin rests on the
  paws; preserve the current JSON coordinates.
- `front_compact_sprawl_happy_v1.json` and its extra-fat front sprawl body are
  retained only as an experiment. The owner found that version too fat. Do
  not treat it as approved or use it in animation without a new review.
- The three-quarter relaxed sleeping pose is owner-approved:
  `characters/companion_v1/poses/lie_three_quarter_sleeping_v1.json`. It uses
  `lie_three_quarter/body_lie_three_quarter_compact_v2.png` with the long-ear
  `heads_v1/sleeping_bowl.png` head. This is a normal-neck-height sleeping
  pose, not the front chin-on-paws pose. Preserve the current body/head sizes
  and coordinates; the mouth is aligned above the gap between both front
  paws.
- Seven long-ear low three-quarter head candidates now exist under
  `assets/parts/companion_v1/lie_three_quarter/heads_v1/`: sleeping bowl,
  sleepy half-open, awake sweet, frightened, delighted open-mouth, wink/pass,
  and puzzled. Only the sleeping-bowl head is currently approved in an
  assembled pose.
- `characters/companion_v1/poses/lie_three_quarter_deep_sleep_v1.json` is also
  owner-approved. It shares the relaxed sleeping body's final dimensions and
  moves the same sleeping head down exactly 80px to `(150, 265)`. Preserve
  both sleep variants: normal-neck relaxed sleep and lowered-head deep sleep.
- The left-ear-grab angry expression is owner-approved. Its pose is
  `characters/companion_v1/poses/ear_grab_left_angry_squeezed_preview.json`;
  it uses the hand-painted three-stroke
  `eye_angry_squeezed_left_v2.png`, mirrored for the right eye, with the
  existing round wow mouth. `desktop_pet/ear_grab_preview.py` now uses this
  pose by default. Keep the neutral grab pose as an alternate, and do not
  restore the rejected straight, vector-like angry-eye treatment.
- The approved right-ear counterpart is
  `characters/companion_v1/poses/ear_grab_right_angry_squeezed_preview.json`.
  It is a strict mirror of the left-ear pose, including its right-ear grab
  anchor at `[673, 72]`; do not redraw it independently.
- Do not produce a rear-facing horizontal walk, run, or bound cycle. The owner
  explicitly chose the existing strict-side locomotion, mirrored as needed,
  for all ordinary left/right travel. Rear art remains limited to motion into
  the screen and vertical departure/landing.
- Tail grabbing has been explicitly abandoned. The front sitting pose has no
  central visible tail, and the rotated strict-side experiment was unsuitable.
  Do not spend further art or implementation effort on tail-grab behavior.
- Body grabbing has also been explicitly abandoned because it requires
  dedicated hanging limbs, body deformation, and a separate attachment point.
  The only retained mouse-grab behavior is grabbing by one ear; prioritize
  reusable rotation and swing physics around that ear rather than new body- or
  tail-grab art.
- The first platform-climb reveal is owner-approved:
  `characters/companion_v1/poses/platform_climb_01_ears_paws_preview.json`.
  It shows the manually cleaned paws gripping the window edge, no head, and
  only the upper half of the established short upright ears. Use
  `frame_01_old_ears_half_hidden_v1.png`; do not restore the newly generated
  extra-long platform ears. The white ledge guide is preview-only.
- `platform_climb_03_full_eyes_preview.json` is also owner-approved and is a
  reusable peeking atomic pose. It uses the unchanged approved front-head
  scale, horizontal ears rotated around the original locked ear-root pivots,
  complete visible eyes and nose, hidden chin/body, and the same gripping
  paws. Extend it through modular expression swaps rather than redrawing or
  changing its proportions.
- `platform_climb_04_chin_chest_preview.json` is owner-approved both as the
  fourth climb reveal and as a reusable atomic pose. It has the unchanged
  front-pose scale, restored relaxed drooping ears, complete mouth/chin,
  emerging upper chest, and the same foreground gripping paws. It may support
  window watching, greeting, idle, and cursor-response behaviors through
  expression swaps; preserve its geometry.
- The generic prop pickup and put-down sequence is accepted as a usable first
  version. It uses `prop_pickup_01_notice_carrot_preview.json` through
  `prop_pickup_03_lift_carrot_preview.json`, followed by the existing holding
  pose; put-down reverses the sequence. Reach and lift use prop-free bodies,
  independent prop PNGs, and foreground arm overlays. The current carrot is
  slightly smaller on the ground; production code should retain one prop scale
  throughout rather than generating new art.
- `docs/ASSET_INVENTORY.md` is the concise index of available pose, animation,
  interaction, and prop coverage.
- Atomic-behavior milestone 1/15 is complete. The JSON-driven front registry
  lives under `characters/companion_v1/atoms/front/` and contains 13 approved
  expression/eye atoms, including separate left- and right-eye winks.
  `characters/companion_v1/modifiers/front_controls.json` separately defines
  reusable ear states, pupil/head tracking, head motion, and natural blink;
  these modifiers must not be counted as separate expressions or multiplied
  into JSON combinations. `desktop_pet/front_atomic_preview.py` is the visual
  QA app. Raised ears align their actual bottom roots to the locked front-ear
  anchors and require the taller safety canvas.
- Atomic-behavior milestone 2/15 strict-side sitting S01-S04 is owner-approved.
  The authoritative registry is
  `characters/companion_v1/atoms/side_sit/index.json`. All four atoms share
  `body_side_sit_chubby_color_warm_v5.png` at `(187, 374)`, width `563`, and
  swap the original matched complete `783x855` heads (`neutral`,
  `happy_closed`, `happy_open`, and `wow`) at `(90, 102)`, width `504`.
  `neck_fur_overlay_warm_v1.png` is a mandatory foreground seam cover at the
  same registration. It removes the visible flat neck cut without moving,
  resizing, or altering the four heads. Right-facing variants are mirrors.
  Never use the `*_neck_clean_v2`, `*_standardized_v1`, or
  `neutral_warm_*_face_v1` experiments; they either expose the body neck rim
  or incorrectly rebuild the matched heads.
- Atomic-behavior milestone 3/15 is owner-approved with 12 states only:
  Q01-Q06 are the six matched full-head three-quarter expressions and Q07-Q12
  mirror them. The rejected upright-ear Q13-Q17 drafts mixed a modular front
  face with the three-quarter body and must never be restored. The approved
  head files end in `*_long_near_ear_v1.png`: the near drooping ear is
  extended downward by 18 percent and the far ear's lower tip by about
  9 percent. The far ear remains shorter for perspective, but is no longer as
  stubby as the source. Never warp its upper region: two rejected experiments
  touched the eye/cheek and produced visible defects. All face pixels, ear
  roots, registration widths, coordinates, and body art stay unchanged.
  Original short-ear heads remain source material but are not runtime assets
  for 3/15.
- Atomic-behavior milestone 4/15 rear views is owner-approved. The registry is
  `characters/companion_v1/atoms/rear/index.json`: R01 is straight rear, R02
  and R03 are the matched rear three-quarter pose and its mirror, and R04/R05
  are the discrete side-left ↔ rear-three-quarter ↔ straight-rear turn
  sequences. Rear frames remain unchanged. Only the approved side-sit frame is
  translated down by 63 px inside the sequence so all frames share the rear
  ground line; never scale the approved poses to fake alignment.
- Atomic-behavior milestone 6/15 ground locomotion is owner-approved. The
  authoritative registry is `characters/companion_v1/atoms/ground/index.json`
  and contains M01-M12: sit/move transitions, in-place trot, directional
  travel, patrol, and both screen-edge turns. All use the unified 900x900
  canvas and approved `y=830` ground line. The four existing strict-side heads
  (neutral, happy closed-eye, happy open-mouth, and wow) are all retained as
  interchangeable locomotion expression modifiers in
  `characters/companion_v1/modifiers/ground_expressions.json`; they do not
  multiply the twelve atomic IDs. The neck-fur overlay remains mandatory when
  swapping these complete heads.
- Atomic-behavior milestone 7/15 strict-side jumping is owner-approved. The
  authoritative J01-J08 registry is
  `characters/companion_v1/atoms/side_jump/index.json`. It reuses the approved
  side-jump art for in-place, directional travel, platform-up, and
  platform-down trajectories in both directions; no jump art is redrawn.
  The same four strict-side heads used by 6/15 are valid orthogonal expression
  modifiers, with their original per-frame head rotations and mandatory neck
  overlay preserved.
- Atomic-behavior milestone 8/15 front falling and landing is owner-approved.
  Its D01-D06 registry is
  `characters/companion_v1/atoms/front_fall/index.json`. D01-D04 expose the
  approved sequence phases, D05 is the complete six-frame fall, and D06 holds
  the approved low recovery before returning control to
  `front.sit.neutral`. The current desktop preview looks somewhat large; this
  is a runtime display-scale calibration issue for later integration. Preserve
  the full-resolution source frames and do not resize or regenerate them.
- Atomic-behavior milestone 9/15 rear vertical movement is owner-approved.
  Its V01-V04 registry is
  `characters/companion_v1/atoms/rear_vertical/index.json`: takeoff, airborne
  loop, descent/landing, and the complete jump. It uses the approved
  `frame_03_vertical_airborne_v2_connected.png` and recovers into
  `rear_straight_v1.png`. The desktop preview may be too large relative to
  other groups; later adjust one runtime scale for the whole group while
  preserving every source image and the approved per-frame size relationship.
- Atomic-behavior milestone 10/15 platform climb and peeking is owner-approved.
  Its unique visual/runtime registry is
  `characters/companion_v1/atoms/platform/index.json` and contains P01-P11
  plus P17. P12-P16 are deliberately excluded from that registry because they
  merely reuse the approved 5/15 lying/sleeping atoms with a runtime platform
  anchor. P01 and P07 must use
  `frame_01_old_ears_half_hidden_v1.png`, the approved short upright-ear crop;
  never restore the rejected extra-long platform ears. The QA preview uses a
  fixed 0.42 coordinate scale across mixed safety canvases. White ledge guides
  are preview-only; production clips layers against the actual window edge.
- Atomic-behavior milestone 11/15 ear grabbing is owner-approved. Its G01-G09
  registry is `characters/companion_v1/atoms/ear_grab/index.json`. Left and
  right anchors are locked at `[427,72]` and `[673,72]`; the right rig is a
  strict mirror. Both sides use the mouse-driven inverted-pendulum model and
  release into 8/15 D01. Angry squeezed eyes are the default interaction
  expression and the neutral/resigned face remains selectable. Body grabbing
  and tail grabbing remain explicitly excluded.
- Atomic-behavior milestone 12/15 props and holding is owner-approved. Its
  H01-H07 registry is `characters/companion_v1/atoms/holding/index.json` and
  covers empty hands plus all six props on the locked 800x900 canvas. Preserve
  per-prop foreground hand registration: general forearms for ordinary props,
  palm-only overlays for the heart pillow, and the accepted carrot-specific
  offsets. Do not normalize these placements. The QA carousel supports
  left-button dragging and right-click close.
- Atomic-behavior milestone 13/15 generic prop interaction is owner-approved.
  Its O01-O12 registry is
  `characters/companion_v1/atoms/prop_interaction/index.json`. One shared
  notice/reach/lift/lower/release skeleton supports envelope, coffee mug,
  heart pillow, both Christmas baubles, and carrot by substituting the
  matching H02-H07 prop asset and width. Grounded stages align every prop
  bottom to `y=880` on the 800x900 canvas, leaving 20px of safety padding.
  Do not return to center-based ground alignment; it clipped the lower edge of
  taller props.
- Atomic-behavior milestone 14/15 desktop controls is owner-approved. C01-C10
  are registered in
  `characters/companion_v1/atoms/desktop_control/index.json`; reusable geometry
  and scheduling primitives live in `desktop_pet/desktop_control_atomic.py`.
  The set covers dragging, monitor clamping and destination choice,
  multi-monitor coordinates, ground/platform alignment, support movement or
  loss, idle scheduling, and safe interruption. It intentionally reuses the
  6/15 autonomous preview because it adds no new art. All four approved
  strict-side heads (neutral, happy-closed, happy-open, and wow) are compatible
  expression modifiers and must not be counted as new control behaviors.
- Milestone 15/15 is the unified engineering runtime, not another art group.
  `desktop_pet/behavior_catalog.py` normalizes the first fourteen groups into
  128 callable atoms, while `desktop_pet/behavior_state_machine.py` enforces
  required routes and global interrupt priorities. The mixed sequence in
  `desktop_pet/unified_runtime_preview.py` is a QA path only; do not treat its
  arbitrary idle/movement/carrot/platform/fall order as intended autonomous
  behavior or character storytelling.
- The agreed post-art architecture is recorded in
  `docs/LLM_PERSONALITY_ARCHITECTURE.md`. The companion must live autonomously
  without an LLM through local time, personality, needs, recent history, and
  world-state scoring. An optional replaceable LLM layer may plan and converse,
  while Jira, GitHub, Outlook, Teams, and future MCP tools remain behind a
  permission, confirmation, audit, and prompt-injection safety gateway.
  Personality affects tone and behavior preference but never permissions.
- Prop holding is now strictly stationary. The pet must put down any held prop
  before walking, trotting, jumping, climbing, falling intentionally, or
  crossing monitors. The earlier whole-body-bounce carrying allowance is
  superseded. Do not add carrying behavior without approved compatible art.
- Runtime display scaling is shrink-only. Calculate target visible height from
  the current monitor's available logical work area:
  `min(380px, work_area_height * 0.30)`, exclude transparent canvas padding,
  and cap runtime scale at `1.0`. Never enlarge source art. Preserve per-group
  visual calibration and interpolate smoothly when moving across monitors.

## Next Step
First turn `docs/LLM_PERSONALITY_ARCHITECTURE.md` into capability, personality,
dynamic-state, scheduler, LLM-tool, and MCP-policy schemas. Build the offline
time- and personality-driven autonomous-life version before connecting an LLM.
Then add one replaceable model adapter and one read-only MCP integration.
Implement shrink-only per-monitor display calibration without resizing source
art. Do not produce more art speculatively; return to art only for a named
defect visible during desktop playback.
