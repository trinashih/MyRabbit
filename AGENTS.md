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

## Next Step
Reuse the approved strict-side seated scale, ground line, warm palette, and
head-to-body relationship for lying and standing side poses. Do not
recalibrate the seated pose without a named visual defect.
