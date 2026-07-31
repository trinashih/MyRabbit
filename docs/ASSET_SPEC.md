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

Both original and horizontally mirrored pose JSON files are stored under
`characters/companion_v1/poses/`.

## Rear Poses

Rear assets live under `assets/parts/companion_v1/rear/`.

- straight rear;
- three-quarter rear;
- mirrored three-quarter rear.

Their rendered alpha bounds are aligned with the standard seated pose: visible
top `y=161`, visible bottom `y=889`.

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

## Naming

- Version generated revisions with `_v1`, `_v2`, and so on.
- Never overwrite an earlier generated revision during visual iteration.
- Pose JSON names describe view, state, expression, and mirrored status.
- Keep reusable character art under `assets/parts/companion_v1/`.
