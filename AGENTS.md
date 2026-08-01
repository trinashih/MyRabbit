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
- Sit-to-trot and trot-to-sit are currently direct pose switches. Transition
  art has not been created and is the main visible limitation of this preview.

## Next Step
Review the autonomous sit/trot loop at normal desktop speed. If its movement
is accepted, create short sit-to-trot and trot-to-sit transition frames before
adding more autonomous states. Do not recalibrate the approved seated pose or
small-trot rig without a named visual defect.
