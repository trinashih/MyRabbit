# Companion Asset Inventory

This is the practical index of art and animation states currently available
for the companion. `docs/ASSET_SPEC.md` remains the source of exact filenames,
coordinates, and locked visual decisions.

## Ready to Use

### Core poses and expressions

- Modular front sitting pose with reusable eyes, pupils, mouths, blush, and
  relaxed or raised ear states.
- Approved strict-side sitting pose, mirrored for the opposite direction.
- Approved rear sitting pose.
- Approved three-quarter and mirrored three-quarter poses.
- Six full-head three-quarter expressions for static states.
- The modular upright-ear drafts that combine a front face with the
  three-quarter body are excluded; use only the matched full-head set and its
  mirrored versions.
- Seven long-ear low three-quarter expression candidates; the sleeping-bowl
  head is approved in assembled sleeping poses.
- Angry squeezed-eye expression for either left- or right-ear grabbing.

### Resting and sleeping

- Compact strict-side lying pose.
- Compact front sleeping pose with chin resting on both paws.
- Three-quarter relaxed sleeping pose at normal neck height.
- Three-quarter deep-sleep pose with the head lowered by 80 px.
- Awake, sleepy, wink/pass, frightened, delighted, and puzzled head variants
  are available for future expression swaps.

### Locomotion and transitions

- Six-stage strict-side jump cycle, mirrored for the opposite direction.
- Six-frame strict-side small-trot cycle, mirrored for the opposite direction.
- Sitting-to-trot and trot-to-sitting transition bodies with a shared ground
  line.
- Autonomous side patrol preview with turning, stopping, and drag placement.
- Six-stage front-facing fall, impact, squash, and recovery.
- Five-stage rear-facing vertical jump and recovery.

### Window and platform life

- Ears-and-paws first reveal from below a window edge.
- Eyes-only/partial-head reveal.
- Full-eye horizontal-ear peek.
- Chin-and-chest reveal with relaxed drooping ears.
- Full front sit aligned to the platform edge.
- Existing lying and sleeping poses can be aligned to a platform by the
  renderer; no separate window-frame artwork is baked into the character.

### Resting and sleeping

- Front compact chin-on-paws sleep (L07).
- Three-quarter relaxed sleep and lowered-head deep sleep (L08-L09).
- Supplemental strict-side compact lying compositions SL01-SL04 reuse the
  approved S01-S04 heads and mirror at runtime for right-facing states.

### Mouse interaction

- Left-ear grab with a hanging front body, angry squeezed eyes, and a fixed
  ear attachment anchor.
- Right-ear grab is a strict mirror with its own recorded anchor.
- Desktop preview includes mouse-driven inverted-pendulum swinging and release
  into the approved front-fall sequence.

### Props

- Transparent envelope, coffee mug, heart pillow, mint Christmas bauble,
  pink-purple glass Christmas bauble, and carrot.
- Approved three-quarter holding compositions with paws above each prop.
- Generic notice, reach, lift, hold, and reverse put-down sequence.
- The reach and lift poses use independent prop layers between the body and
  foreground arms, so the same motion can be reused for all props.

## Usable Candidates

- The generic prop pickup/put-down sequence is visually accepted as a working
  first version. The carrot is slightly smaller on the ground than in the
  hands. Production code should preserve one prop scale throughout the
  sequence; this does not require new artwork.
- Several platform-climb construction layers and reference poses are retained
  because they document pivots, clipping, and ledge alignment.
- Minor fast-motion seams and small calf-tuft differences are acceptable at
  playback speed unless a concrete visible defect is found.

## Explicitly Excluded

- Tail grabbing.
- Body grabbing.
- Rear-facing horizontal walking, running, or bounding.
- The early independently generated trot frames with leg-identity swaps.
- The extra-fat front sprawl experiment as an animation default.
- The straight/vector-like first angry-eye experiment.
- Carrot-baked pickup bodies as final reusable frames; generic bodies and an
  independent prop layer are the supported implementation.

## Production Rule Going Forward

The planned art coverage is complete enough to begin behavior integration.
Do not create more images speculatively. Reuse mirroring, clipping, rotation,
translation, scale, physics, expression swaps, and independent prop layers.
Only return to art production for a named defect visible in the implemented
desktop behavior.
