# Companion v1 Asset Specification

This document records approved production decisions for the current character.
Do not regenerate an approved asset unless a named defect requires it.

## Coordinate System

- Character pose canvas: `800×900` RGBA.
- All pose positions use top-left pixel coordinates.
- Preserve transparent padding when it is part of a registered asset.
- The visible ground line should remain consistent between pose transitions.

## Layering

The current static compositions use this order:

1. tail or rear accessory;
2. body;
3. prop;
4. full head or modular head;
5. foreground paw masks when a prop must appear held.

Full-head special poses disable mouse tracking. Modular front-facing poses may
later support eye, pupil, head, and ear movement.

## Approved Prop-Holding Pose

Configuration:
`characters/companion_v1/poses/three_quarter_hold_props_neutral.json`

- Canvas: `800×900`.
- Tail: `lie_side/tail_lie_side.png`, `(600, 720)`, width `112`.
- Body: `body_hold_props_v6.png`, `(175, 338)`, width `500`.
- Neutral full head: `three_quarter_heads/neutral.png`, `(155, 90)`,
  width `560`.
- Mouse tracking: disabled.
- Initial prop anchor: center `(421, 585)`, recommended width `230`.
  This anchor is provisional until each prop is visually calibrated.

The body requirements that are now approved:

- upright torso suitable for holding an object;
- two inward-facing front paws;
- exactly three visible digits and two separator grooves per front paw;
- plump cream belly with a convex bottom close to the ground;
- belly overlaps the inner viewer-left thigh naturally;
- one central pad and three toe pads on each hind foot;
- low outer thigh fur tufts on both sides;
- complete lower outline with transparent safety padding.

## Full-Head Three-Quarter Expressions

Assets live under:
`assets/parts/companion_v1/three_quarter_heads/`

Registered variants:

- `neutral.png`
- `happy_open.png`
- `wow.png`
- `happy_closed.png`
- `unimpressed.png`
- `wink.png`

All six share a `360×356` registration canvas. Do not crop them independently
or expression changes will cause the head to jump.

For atomic set 3/15, the approved runtime variants are the corresponding
`*_long_near_ear_v1.png` files. They preserve every face pixel while extending
the near drooping ear downward by 18 percent around its locked root and the
far ear tip by approximately 9 percent. The far-ear edit is restricted to its
lower tip; never extend its upper region because that overlaps the eye and
cheek in this three-quarter artwork. The taller transparent canvas prevents
tip clipping without changing the registered width or head position.
Q01-Q06 use these six heads; Q07-Q12 mirror the same files. The original
short-ear PNGs remain source material and must not be selected by the atom
poses.

Both original and horizontally mirrored pose JSON files are stored under
`characters/companion_v1/poses/`.

## Rear Poses

Rear assets live under `assets/parts/companion_v1/rear/`.

- straight rear;
- three-quarter rear;
- mirrored three-quarter rear.

Their rendered alpha bounds are aligned with the standard seated pose: visible
top `y=161`, visible bottom `y=889`.

Atomic set 4/15 uses these three rear views as R01-R03. R04 and R05 are
three-frame discrete turns between the approved left-facing side sit, rear
three-quarter, and straight rear. The side-sit frame receives only a runtime
`(0, 63)` translation to match the rear ground line. Do not rescale or redraw
any frame for this transition.

## Approved Full-Side Seated Pose

Configuration:
`characters/companion_v1/poses/side_full_sit_neutral.json`

- Canvas: `800×900`.
- Body: `side_full/body_side_sit_chubby_color_warm_v5.png`,
  `(187, 374)`, width `563`.
- Bound neutral head:
  `side_heads/neutral_medium_ear_color_warm_v8.png`, `(90, 102)`,
  width `504`.
- Ground reference: `y=830`.
- Mouse tracking: disabled because the side face and ears are baked into one
  registered head.

This pose was calibrated directly beside the approved front desktop pet. The
body is shortened and widened, the final composition is three percent smaller
than the larger comparison draft, and the head is shifted toward the face
direction. It uses the medium-length ear revision. Mint fur is hue-matched
toward the approved front assets, while cream fur is warmed toward the front
pose's ivory tone.

Do not return to the taller blue-green body or extra-long side ear unless a
specific animation requires a new variant.

## Approved Strict-Side Sitting Expression Set (Atomic Set 2/15)

The only approved JSON-driven S01-S04 set is:

- Registry: `characters/companion_v1/atoms/side_sit/index.json`.
- Shared body: `side_full/body_side_sit_chubby_color_warm_v5.png`,
  `(187, 374)`, width `563`.
- All four complete heads use `(90, 102)`, width `504`.
- S01: `side_heads/neutral.png`.
- S02: `side_heads/happy_closed.png`.
- S03: `side_heads/happy_open.png`.
- S04: `side_heads/wow.png`.
- Shared foreground seam cover:
  `side_heads/neck_fur_overlay_warm_v1.png`, `(90, 102)`, width `504`.
- Canvas: `800x900`; ground reference: `y=830`.
- Right-facing versions are full-canvas mirrors of these same four atoms.

These four heads were produced as one matched `783x855` set. Keep each head
complete and swap it at the same registration; do not extract face patches,
independently resize a head, or move a head vertically to hide the neck seam.
The seam cover is mandatory because the matched heads have a flat lower cut
and the newer approved chubby body has an outlined oval neck opening.

Do not use any of the following experiments in poses or animation:

- `side_heads/*_neck_clean_v2.png` (exposes the body's neck opening);
- `side_heads/*_standardized_v1.png` (obsolete deletion-mask experiment);
- `side_heads/neutral_warm_*_face_v1.png` (face-patch experiment);
- `side_full/body_side_sit_fur_v2.png` for this atom set (old small body);
- the older non-standardized `side_full_sit_happy_*.json` and
  `side_full_sit_wow.json` registrations.

## Handheld Props

Transparent prop assets live under:
`assets/parts/companion_v1/props/`

Current variants:

- `envelope_v1.png`
- `coffee_mug_v1.png`
- `heart_pillow_v1.png`
- `christmas_bauble_v1.png`
- `christmas_bauble_pink_v1.png`
- `carrot_v1.png`

The artwork is approved as a starting point, but composition values are not
final. Before final approval, render every prop in the character's hands and
calibrate:

- width and position;
- rotation if needed;
- which parts sit behind the paws;
- foreground paw masks;
- whether the prop obscures too much of the face or belly.

### Provisional Holding Layers

The current prop compositions use dedicated foreground hand layers above each
prop. Keep the prop below the hands and above the full head/body layers.

- General left hand: `forearm_left_from_body_v1.png`, `(217, 550)`, width `127`.
- General right hand: `forearm_right_hold_v5.png`, `(478, 525)`, width `144`.
- Carrot left hand: `(217, 551)`, width `127`.
- Carrot right hand: `(478, 534)`, width `144`.
- Heart pillow uses palm-only layers because the general forearms look
  unnatural against the wide pillow:
  - left: `palm_left_from_body_v1.png`, `(217, 550)`, width `127`;
  - right: `palm_right_from_body_v1.png`, `(488, 567)`, width `144`.

These placements are provisionally accepted. Do not normalize them back to one
shared coordinate set without a new visual review.

## Front Belly Proportion

The owner prefers the fuller, rounder belly introduced by the first
front-facing fall candidates under
`assets/parts/companion_v1/animations/front_fall/`. Use that silhouette as the
reference for future front-facing body art:

- keep continuous volume from the chest through the lower abdomen;
- keep the lower belly broad and visibly round between the hind paws;
- avoid the narrow, tapered middle of the older modular `body.png`;
- retain the character's short, soft, heavy-looking proportions.

The existing modular front expressions all reuse `body.png`. If the old front
belly is revised, replace or version that shared body once rather than
redrawing every expression. The three-quarter prop-holding body already has an
acceptable round belly and should not be regenerated for this reason alone.

## Approved Front Fall and Impact

The approved six-stage front-facing fall sequence lives under:
`assets/parts/companion_v1/animations/front_fall/`.

Final transparent animation assets:

- `frame_01_support_lost_v2_connected.png`
- `frame_02_headfirst_fall_v2_connected.png`
- `frame_03_preimpact_tuck_v2_connected.png`
- `frame_04_first_contact_v2_connected.png`
- `frame_05_max_squash_v2_connected.png`
- `frame_06_recovery_crown_scale_v5_connected.png`

The motion is support loss, head-first fall, pre-impact tuck, first contact,
maximum squash, and low sprawled recovery. The final recovery frame must retain
one large three-leaf crown on the forehead and one separate round fluffy tail
behind the torso. Do not substitute earlier recovery revisions with a small
forehead crown, leaf-shaped tail, or duplicated crown.

The magenta sources require border-connected chroma removal. Global color
distance removal damaged the pink cheeks and paw pads, so approved previews use
`tools/remove_connected_chroma.py`. The desktop preview is
`desktop_pet/front_fall_preview.py`; the GIF builder is
`tools/build_front_fall_preview.py`.

All front-fall frames must use one shared source-pixel scale. Do not normalize
each frame to the same visible bounding-box width: the impact and recovery
poses spread horizontally, and width normalization makes their heads visibly
smaller. The first-contact frame is the display-size calibration reference;
later, wider silhouettes retain the same scale and are allowed to occupy more
screen width.

## Ear-grab expression

The approved left-ear-grab expression is
`characters/companion_v1/poses/ear_grab_left_angry_squeezed_preview.json`.
It uses `eye_angry_squeezed_left_v2.png` for the left eye and mirrors the same
asset for the right eye. The eye is a soft watercolor three-stroke squeeze:
two curved diagonals and one short middle stroke, loosely forming `>` on the
left and `<` on the right. Pair it with `expressions/mouth_wow_v2.png`.
Preserve its hand-painted, slightly imperfect line quality; do not replace it
with straight vector-like strokes. The earlier neutral grab pose remains
available but is not the default interactive expression.

The right-ear counterpart is a strict horizontal mirror:
`characters/companion_v1/poses/ear_grab_right_angry_squeezed_preview.json`.
Its grab anchor is `[673, 72]`, mirrored from the left pose's `[427, 72]`.
Do not redraw or independently resize the right-ear version.

## Approved Rear Vertical Jump

The approved rear-facing vertical jump assets live under:
`assets/parts/companion_v1/animations/rear_jump/`.

Final motion assets:

- `frame_01_anticipation_v1_connected.png`
- `frame_02_takeoff_v1_connected.png`
- `frame_03_vertical_airborne_v2_connected.png`
- `frame_04_descent_tuck_v1_connected.png`
- `frame_05_compressed_landing_v1_connected.png`

Recovery uses the existing approved
`assets/parts/companion_v1/rear/rear_straight_v1.png`.

This is a vertical screen-space jump, not a jump away into depth. Preserve the
character's apparent area from takeoff through the airborne frame. Code moves
the sprite upward and downward; it must not scale the character smaller at the
apex. The approved third frame keeps the takeoff body's visual size and changes
the motion primarily by sweeping both long ears upward.

The first generated airborne extension with wide wing-like ears and shrinking
perspective is not approved. Desktop playback is
`desktop_pet/rear_jump_preview.py`; the GIF builder is
`tools/build_rear_jump_preview.py`.

## Approved Strict-Side Compact Lying Pose

The approved compact, chubby strict-side lying body is:

- `assets/parts/companion_v1/side_full/body_side_lie_compact_chubby_v6.png`

The assembled neutral pose is:

- `characters/companion_v1/poses/side_full_lie_neutral_short_v1.json`

Use its 900x900 canvas and `ground_y: 830`. The wider canvas is intentional:
the earlier 800px composition clipped the right side of the fluffy tail.
Preserve the shortened chest-to-rump length while retaining the substantial
chest depth, rounded low belly, thick folded legs, full rump, and ground-level
hind-thigh fur. Earlier `short_v3`, `short_v4`, and compact `v5` experiments
are not approved for animation because their assembled body looked too small
or thin beside the approved locomotion cycle.

### Supplemental side-lie expressions

The accepted side-lie expression compositions use:

- `assets/parts/companion_v1/side_full/body_side_lie_compact_chubby_v8_warm_deep.png`
- `characters/companion_v1/atoms/side_lie/index.json`

SL01-SL04 reuse the approved S01-S04 strict-side full heads on the compact
lying body: neutral, closed-eye smile, open-mouth smile, and wow. They share
the v6 silhouette and `ground_y: 830`; only the mint fur color is shifted
slightly warmer and deeper to match those heads. Right-facing states are
runtime mirrors. These are reusable pose-expression compositions, not four
new head artworks.

## Approved Front Compact Sleeping Pose

The approved headless body is:

- `assets/parts/companion_v1/lie_front/body_lie_front_compact_chubby_v1.png`

The approved assembled sleeping pose is:

- `characters/companion_v1/poses/lie_front_sleeping_compact_v1.json`

It uses a 900x900 canvas with `ground_y: 830`. The body is a low, short,
front-facing slight-three-quarter rest with both cream paws forward. Small
outer hind-leg tufts sit near the ground, and the tail remains a separate
layer behind the body.

The reusable `head_base.png`, separate lying ears, blush, mirrored
`eye_closed_sleeping_bowl_left.png`, and closed mouth remain modular. The
current head/face/ear coordinates are the visually approved chin-on-paws
placement after incremental downward alignment; do not reset them to the
earlier floating-head positions.

`front_compact_sprawl_happy_v1.json` and
`lie_front/body_front_compact_sprawl_sit_v1.png` are provisional experiments,
not approved assets. They were considered cute but too fat for the current
character proportions.

## Approved Three-Quarter Relaxed Sleeping Pose

The approved assembled relaxed sleeping pose is:

- `characters/companion_v1/poses/lie_three_quarter_sleeping_v1.json`

It uses:

- `assets/parts/companion_v1/lie_three_quarter/body_lie_three_quarter_compact_v2.png`
- `assets/parts/companion_v1/lie_three_quarter/heads_v1/sleeping_bowl.png`

This pose is intentionally different from the approved front chin-on-paws
sleeping pose. The head remains attached at a normal neck height while the
body lies down with closed sleeping-bowl eyes; do not lower the head until its
chin rests directly on the paws. The current approved composition uses a
1000x900 canvas, body at `(171, 332)` with width `735`, and head at
`(150, 185)` with width `600`. The mouth is aligned over the gap between the
two front paws. The tail remains a separate layer behind the body.

The other heads under `lie_three_quarter/heads_v1/` are reusable candidates
for lying-awake expressions. They share the long-ear mother silhouette but
have not all been individually approved in assembled desktop poses.

The approved deep-sleep variation is:

- `characters/companion_v1/poses/lie_three_quarter_deep_sleep_v1.json`

It keeps the same body, tail, scale, and horizontal head alignment as the
relaxed sleeping pose, but lowers the sleeping head by exactly 80px to
`(150, 265)`. This is the chin-lowered deep-sleep state. Do not replace the
normal-neck relaxed sleeping pose with it; both are intentionally retained.

## Approved Platform Climb First Reveal

The approved first frame for climbing upward from behind a window is:

- `characters/companion_v1/poses/platform_climb_01_ears_paws_preview.json`

It uses the established short upright-ear asset `ear_upright_left.png`, not
the newly generated extra-long platform ears. Both ears are lowered so only
approximately their upper half appears above the platform. The head remains
fully hidden. The two manually cleaned paws grip the platform edge, with the
preview guide crossing approximately halfway through each paw.

The reproducible clipped ear layer is:

- `assets/parts/companion_v1/animations/platform_climb/frame_01_old_ears_half_hidden_v1.png`

The platform guide is preview-only. Production rendering must use the detected
application-window edge and clip all art below it.

The approved third reveal frame is:

- `characters/companion_v1/poses/platform_climb_03_full_eyes_preview.json`

It retains the approved front-head dimensions and uses the original drooping
ears rotated around their locked root pivots at `(206, 204)` and `(434, 204)`.
The widened canvas does not scale the character. The head is raised enough to
show the complete eyes and nose while the chin, mouth, and body remain behind
the platform; the cleaned paws keep gripping the same edge.

Treat this as a reusable peeking atomic pose, not only as one climb frame.
Preserve its head size, horizontal-ear pivots, reveal height, paws, and ledge
alignment. Alternate eye, pupil, blush, and mouth layers may create observing,
surprised, puzzled, delighted, wary, or other expression-driven behaviors.

The approved fourth reveal frame is:

- `characters/companion_v1/poses/platform_climb_04_chin_chest_preview.json`

It restores the approved relaxed drooping ears, exposes the complete mouth and
chin, begins revealing the upper chest, and keeps the cleaned paws gripping
the same platform edge in the foreground. It is also an approved reusable
atomic pose for leaning over a window, watching the user, greeting, idling, or
responding to the cursor. Preserve its original front-pose scale, relaxed-ear
placement, reveal height, and paw/ledge alignment; expression layers may vary.

## Naming

- Version generated revisions with `_v1`, `_v2`, and so on.
- Never overwrite an earlier generated revision during visual iteration.
- Pose JSON names describe view, state, expression, and mirrored status.
- Keep reusable character art under `assets/parts/companion_v1/`.

## Generic Prop Pickup and Put-down

The accepted first-pass sequence uses:

- `prop_pickup_01_notice_carrot_preview.json`;
- `prop_pickup_02_reach_carrot_preview.json`;
- `prop_pickup_03_lift_carrot_preview.json`;
- the existing approved prop-holding pose.

Put-down plays the lift and reach stages in reverse. Reach and lift are
composable: a prop-free body is behind the existing transparent prop PNG, and
the extracted foreground arms are above it. Preserve the layer order: body,
prop, foreground arms, head.

The current carrot preview is slightly smaller on the ground than when held.
This is a placement-scale issue, not an art requirement. Production behavior
must select one per-prop scale and retain it through notice, reach, lift,
holding, and put-down. Do not bake props into new body images.
