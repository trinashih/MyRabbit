# Companion Atomic Behavior Catalog

This document is the implementation checklist for the desktop-pet state
machine. An atomic behavior is the smallest independently callable state or
clip that can start, update, finish, and report its result.

Individual animation frames are not separate behaviors. A six-frame trot is
one behavior. Different expressions, views, and travel directions are separate
behaviors when they have a distinct approved visual result.

## Status

- **Previewed**: a desktop preview already demonstrates the behavior.
- **Art ready**: required art exists, but the behavior is not yet connected to
  the unified runtime.
- **Composable**: no new art is expected; implementation uses existing layers,
  mirroring, clipping, rotation, movement, or expression swaps.
- **Excluded**: deliberately outside the project scope.

## A. Front-facing idle and expressions

| ID | Atomic behavior | Status |
| --- | --- | --- |
| F01 | Front sit, neutral | Art ready |
| F02 | Front sit, happy open mouth | Art ready |
| F03 | Front sit, wow round mouth | Art ready |
| F04 | Front sit, happy closed eyes | Art ready |
| F05 | Front sit, smiling closed eyes | Art ready |
| F06 | Front sit, sleeping closed eyes | Art ready |
| F07 | Front sit, funny squished/unimpressed | Art ready |
| F08 | Front sit, angry squeezed eyes and wow mouth | Art ready |
| F09 | Front idle blink | Composable |
| F10 | Front wink left eye | Art ready |
| F11 | Front wink right eye | Art ready |
| F12 | Front idle half-open/squint | Composable |
| F13 | Front idle eyes opened wide | Composable |
Expression swaps may be combined with the controls below. They are modifiers,
not separate expression atoms:

- pupils follow cursor;
- head follows cursor;
- ear state: relaxed down, raised, or horizontal;
- head tilt/rotation;
- horizontal head shake;
- vertical nod;
- natural blink timing.

Each modifier can be applied to any compatible expression. They must not
multiply the atomic-expression count.

## B. Strict-side sitting expressions

Left and right are separate callable behaviors even though right-facing art is
normally produced by mirroring.

| ID | Atomic behavior | Status |
| --- | --- | --- |
| S01 | Side sit left, neutral | Previewed |
| S02 | Side sit left, happy closed | Art ready |
| S03 | Side sit left, happy open | Art ready |
| S04 | Side sit left, wow | Art ready |
| S05 | Side sit right, neutral | Composable |
| S06 | Side sit right, happy closed | Composable |
| S07 | Side sit right, happy open | Composable |
| S08 | Side sit right, wow | Composable |

## C. Three-quarter expressions

The approved full-head three-quarter set disables live mouse tracking. Mirrored
variants count as separate atoms.

| ID | Atomic behavior | Status |
| --- | --- | --- |
| Q01 | Three-quarter left, neutral | Art ready |
| Q02 | Three-quarter left, happy closed | Art ready |
| Q03 | Three-quarter left, happy open | Art ready |
| Q04 | Three-quarter left, unimpressed | Art ready |
| Q05 | Three-quarter left, wink | Art ready |
| Q06 | Three-quarter left, wow | Art ready |
| Q07 | Three-quarter right, neutral | Art ready |
| Q08 | Three-quarter right, happy closed | Art ready |
| Q09 | Three-quarter right, happy open | Art ready |
| Q10 | Three-quarter right, unimpressed | Art ready |
| Q11 | Three-quarter right, wink | Art ready |
| Q12 | Three-quarter right, wow | Art ready |
The earlier Q13-Q17 upright-ear drafts are excluded. They mixed the modular
front face with the three-quarter body and do not match the approved character
design. Do not register or preview them as three-quarter atoms.

## D. Rear views

| ID | Atomic behavior | Status |
| --- | --- | --- |
| R01 | Rear straight sit/idle | Art ready |
| R02 | Rear three-quarter left idle | Art ready |
| R03 | Rear three-quarter right idle | Art ready |
| R04 | Turn from side into rear view | Composable |
| R05 | Turn from rear into side view | Composable |

Rear horizontal walking and running are excluded. Ordinary horizontal travel
uses strict-side movement.

## E. Resting and sleeping

| ID | Atomic behavior | Status |
| --- | --- | --- |
| L01 | Side lie awake, facing left | Excluded from 5/15; optional future side-rest state |
| L02 | Side lie sleepy, facing left | Excluded from 5/15; optional future side-rest state |
| L03 | Side lie sleeping, facing left | Excluded from 5/15; optional future side-rest state |
| L04 | Side lie awake, facing right | Excluded from 5/15; optional future mirror state |
| L05 | Side lie sleepy, facing right | Excluded from 5/15; optional future mirror state |
| L06 | Side lie sleeping, facing right | Excluded from 5/15; optional future mirror state |
| L07 | Front compact sleep, chin on paws | 5/15 approved |
| L08 | Three-quarter relaxed sleep, normal neck height | 5/15 approved |
| L09 | Three-quarter deep sleep, chin lowered | 5/15 approved |
| L10 | Wake from sleep | Composable |
| L11 | Settle from awake lie into sleep | Composable |

## F. Ground locomotion

| ID | Atomic behavior | Status |
| --- | --- | --- |
| M01 | Sit to movement transition, facing left | 6/15 approved |
| M02 | Sit to movement transition, facing right | 6/15 approved |
| M03 | Small trot in place, facing left | 6/15 approved |
| M04 | Small trot in place, facing right | 6/15 approved |
| M05 | Travel left with small trot | 6/15 approved |
| M06 | Travel right with small trot | 6/15 approved |
| M07 | Movement to sit transition, facing left | 6/15 approved |
| M08 | Movement to sit transition, facing right | 6/15 approved |
| M09 | Autonomous patrol left | 6/15 approved |
| M10 | Autonomous patrol right | 6/15 approved |
| M11 | Stop at left screen edge and turn | 6/15 approved |
| M12 | Stop at right screen edge and turn | 6/15 approved |

All M01-M12 states accept the four existing matched strict-side head
expressions: neutral, happy with closed eyes, happy with open mouth, and wow.
These are orthogonal expression modifiers and do not create additional atomic
behavior IDs.

## G. Side jumping

| ID | Atomic behavior | Status |
| --- | --- | --- |
| J01 | Full side jump in place, facing left | 7/15 approved |
| J02 | Full side jump in place, facing right | 7/15 approved |
| J03 | Travel left with side jump | 7/15 approved |
| J04 | Travel right with side jump | 7/15 approved |
| J05 | Jump up onto a platform from the left-facing side | 7/15 approved |
| J06 | Jump up onto a platform from the right-facing side | 7/15 approved |
| J07 | Jump down from a platform toward the left | 7/15 approved |
| J08 | Jump down from a platform toward the right | 7/15 approved |

The same six-stage body clip is moved along different physics trajectories;
these are distinct state-machine atoms but do not require new pictures.
The four strict-side heads (neutral, happy closed-eye, happy open-mouth, and
wow) are reusable expression modifiers across J01-J08 and do not create new
atomic IDs.

## H. Front falling and landing

| ID | Atomic behavior | Status |
| --- | --- | --- |
| D01 | Lose support/start falling, front view | 8/15 approved |
| D02 | Continue free fall, front view | 8/15 approved |
| D03 | Front impact and maximum squash | 8/15 approved |
| D04 | Front recovery to low sprawl | 8/15 approved |
| D05 | Complete front fall-to-recovery sequence | 8/15 approved |
| D06 | Recover from low sprawl to normal idle | 8/15 approved |

The approved source artwork remains at full resolution. The desktop preview
currently appears somewhat large; calibrate only its runtime display scale
beside other integrated poses. Do not resize or regenerate the source frames
for this observation.

## I. Rear vertical movement

| ID | Atomic behavior | Status |
| --- | --- | --- |
| V01 | Rear anticipation and vertical takeoff | 9/15 approved |
| V02 | Rear vertical airborne loop | 9/15 approved |
| V03 | Rear vertical descent and landing | 9/15 approved |
| V04 | Complete rear vertical jump | 9/15 approved |

The approved source artwork and its per-frame apparent-size relationship stay
unchanged. The desktop preview may be somewhat large relative to other atom
groups; calibrate the whole group's runtime display scale during integration,
without resizing or regenerating individual source frames.

## J. Window-platform climb and peeking

| ID | Atomic behavior | Status |
| --- | --- | --- |
| P01 | Ears and paws appear from below | 10/15 approved |
| P02 | Partial head/eyes appear from below | 10/15 approved |
| P03 | Full eyes peek with horizontal ears | 10/15 approved |
| P04 | Chin and chest emerge with relaxed ears | 10/15 approved |
| P05 | Complete climb into front platform sit | 10/15 approved |
| P06 | Reverse climb and hide below platform | 10/15 approved |
| P07 | Hold ears-only peek | 10/15 approved |
| P08 | Hold eyes-only peek | 10/15 approved |
| P09 | Hold full-eye horizontal-ear peek | 10/15 approved |
| P10 | Hold chin-and-chest watch pose | 10/15 approved |
| P11 | Platform front sit idle | 10/15 approved |
| P12 | Platform side lie awake | 5/15 atom + platform anchor |
| P13 | Platform side sleep | 5/15 atom + platform anchor |
| P14 | Platform front compact sleep | 5/15 atom + platform anchor |
| P15 | Platform three-quarter relaxed sleep | 5/15 atom + platform anchor |
| P16 | Platform three-quarter deep sleep | 5/15 atom + platform anchor |
| P17 | Platform support disappears | 10/15 approved |

Window geometry and clipping are renderer responsibilities. No window frame is
baked into character art.

P12-P16 are not duplicated visual atoms in the 10/15 registry. They reuse the
approved 5/15 lying/sleeping states and receive a platform anchor at runtime.
The approved P01/P07 art uses
`frame_01_old_ears_half_hidden_v1.png`; the 10/15 comparison preview uses one
fixed 0.42 coordinate scale so that the small ears/paws crop is never enlarged
independently.

## K. Ear grabbing

| ID | Atomic behavior | Status |
| --- | --- | --- |
| G01 | Grab left ear and enter hanging pose | 11/15 approved |
| G02 | Swing while held by left ear | 11/15 approved |
| G03 | Release left ear into front fall | 11/15 approved |
| G04 | Grab right ear and enter hanging pose | 11/15 approved |
| G05 | Swing while held by right ear | 11/15 approved |
| G06 | Release right ear into front fall | 11/15 approved |
| G07 | Left-ear angry squeezed expression while hanging | 11/15 approved |
| G08 | Right-ear angry squeezed expression while hanging | 11/15 approved |
| G09 | Neutral/resigned expression while hanging | 11/15 approved |

Body grabbing and tail grabbing are excluded.

The locked grab anchors are `[427,72]` for the left ear and `[673,72]` for
the mirrored right ear. Swinging is a mouse-driven inverted pendulum; releasing
either ear hands control to D01. The hand-painted angry squeezed eyes remain
the default, while the neutral/resigned face is an interchangeable expression.

## L. Props and holding

Each hold composition is a distinct atomic state because hand placement and
object silhouette differ.

| ID | Atomic behavior | Status |
| --- | --- | --- |
| H01 | Three-quarter neutral, empty hands | 12/15 approved |
| H02 | Hold envelope | 12/15 approved |
| H03 | Hold coffee mug | 12/15 approved |
| H04 | Hold heart pillow | 12/15 approved |
| H05 | Hold mint Christmas bauble | 12/15 approved |
| H06 | Hold pink-purple glass bauble | 12/15 approved |
| H07 | Hold carrot | 12/15 approved |

All seven states preserve the approved 800x900 registration. General props
retain their dedicated forearm overlays, the heart pillow retains palm-only
overlays, and the carrot retains its accepted custom vertical offsets. Do not
normalize these hand placements across props.

## M. Generic prop seeking, pickup, and put-down

These behaviors accept a prop identifier. They are not redrawn once per prop.

| ID | Atomic behavior | Status |
| --- | --- | --- |
| O01 | Notice a prop | 13/15 approved |
| O02 | Look toward a prop | 13/15 approved |
| O03 | Decide to approach a prop | 13/15 approved |
| O04 | Approach a prop | 13/15 approved |
| O05 | Stop beside and inspect a prop | 13/15 approved |
| O06 | Reach toward a prop | 13/15 approved |
| O07 | Lift a prop | 13/15 approved |
| O08 | Transition into the matching hold state | 13/15 approved |
| O09 | Hold or display a prop while stationary | 13/15 approved |
| O10 | Lower a prop | 13/15 approved |
| O11 | Release/put down a prop | 13/15 approved |
| O12 | Return from prop interaction to idle | 13/15 approved |

The prop must retain one scale from ground placement through pickup, holding,
and put-down. All six approved props reuse the same interaction skeleton and
substitute their matching H02-H07 prop width. Grounded stages align the prop
bottom to `y=880` on the 800x900 canvas, retaining 20px of safety padding so
no prop is clipped. O09 forbids locomotion: the prop must be put down through
O10-O11 before any walking, trotting, jumping, climbing, or monitor crossing.

## N. General desktop control atoms

These have no additional character art but must be explicit state-machine
behaviors.

| ID | Atomic behavior | Status |
| --- | --- | --- |
| C01 | User drags the whole pet to a new position | 14/15 approved |
| C02 | Clamp pet to the current monitor | 14/15 approved |
| C03 | Choose an autonomous destination | 14/15 approved |
| C04 | Cross from one monitor to another | 14/15 approved |
| C05 | Align feet/body to desktop ground | 14/15 approved |
| C06 | Align body to a detected window platform | 14/15 approved |
| C07 | React when supporting window moves | 14/15 approved |
| C08 | React when supporting window closes | 14/15 approved |
| C09 | Idle behavior scheduler chooses the next atom | 14/15 approved |
| C10 | Interrupt a behavior safely for user interaction | 14/15 approved |

These controls do not define new character art. Side movement controlled by
C01-C10 may use any of the four approved strict-side heads: neutral,
happy-closed, happy-open, or wow. Expression choice is an orthogonal modifier
and does not multiply the control atom count.

## O. Unified runtime integration (15/15)

This is an engineering integration layer, not a fifteenth set of character
art. It normalizes the first fourteen groups into one catalog, validates
required transition routes, and applies global interruption priorities.

The normalized catalog contains 128 callable atoms. This count includes
explicit mirrored and placement-alias states but does not multiply head shake,
blink, gaze, ear, or expression modifiers into artificial combinations.

Required hand-offs include:

- ear-grab release and platform support loss into `D01`;
- the complete front fall and recovery route back to `F01`;
- the generic prop lifecycle from `O01` through `O12`;
- user dragging taking priority over autonomous actions;
- non-interruptible collision frames completing before another behavior.

`desktop_pet/unified_runtime_preview.py` is QA-only. Its fixed
idle → movement → carrot → platform → fall sequence intentionally exercises
cross-group rendering and state reporting; it is not a formal character story
or an autonomous scheduling policy.

## Deliberately Excluded

| ID | Behavior | Decision |
| --- | --- | --- |
| X01 | Tail grabbing | Excluded |
| X02 | Body grabbing | Excluded |
| X03 | Rear horizontal walk/run/bound | Excluded |
| X04 | Separate carrying walk cycle for every prop | Excluded |
| X05 | Separate redrawn pickup animation for every prop | Excluded |

## Recommended Implementation Order

1. Front idle and expression controller: F01-F13 plus reusable ear, tracking,
   tilt, shake, nod, and blink modifiers.
2. Unified side locomotion and transitions: S01-S08, M01-M12.
3. Side jump with physics trajectories: J01-J08.
4. Platform detection, alignment, and support loss: P01-P17, D01-D06.
5. Ear grabbing as an interruptible interaction: G01-G09.
6. Rest and sleep scheduler: L01-L11.
7. Generic prop lifecycle: H01-H07, O01-O12.
8. Multi-monitor autonomy and global interruption rules: C01-C10.

This order proves the reusable runtime architecture early while using the
largest amount of already-approved art.
