# LLM, Personality, and Autonomous-Life Architecture

This document records the agreed direction for the desktop companion after the
initial atomic-art catalog. It is a design specification only; no new art or
runtime implementation is authorized by this document.

## Product Position

The project is both:

- a living desktop pet that remains functional without an LLM; and
- an optional character-driven work assistant that can use an LLM and
  company-approved MCP connections such as Jira, GitHub, Outlook, and Teams.

The systems remain separated:

```text
user, clock, and desktop events
              |
       decision layer
       /            \
local scheduler   optional LLM
       \            /
     policy and capability gate
       /                     \
pet behavior engine        MCP gateway
```

The pet engine owns animation, physics, collision, legal transitions, and
character capabilities. The LLM may select goals and plans but must never
control image files, animation frames, coordinates, or unrestricted computer
operations directly.

## Operation Without an LLM

The companion must remain alive and useful when offline, when no API key is
configured, or when company policy disables external models.

The local scheduler considers:

- local time and time of day;
- time since waking and sleeping;
- energy, sleepiness, boredom, and mood;
- time since the user's last interaction;
- recent behavior history and repetition penalties;
- nearby virtual props;
- current monitor, ground, and platform support;
- focus/do-not-disturb mode;
- safe and legal behavior transitions.

It may autonomously idle, look at the cursor, change expression, patrol, jump,
peek, rest, sleep, wake, inspect a prop, hold a prop, and put it down.

## Optional LLM Layer

An LLM adds natural-language understanding, cross-tool planning, summaries,
memory, and personality-aware explanations. It does not add physical
capabilities that are absent from the behavior engine.

The LLM should receive a compact world state and a whitelist of high-level
tools such as:

```text
observe_world
get_pet_state
move_to
set_pose
set_expression
look_at
interact_with_prop
use_platform
wait
show_notification
ask_confirmation
```

The behavior engine translates those requests into approved atoms. The model
does not receive arbitrary filesystem, process, or desktop-control access.

The model-provider interface must be replaceable. Expected configurations
include OpenAI, Azure OpenAI, a company-hosted model, a local model, and no
model.

## MCP Gateway and Permission Policy

Jira, GitHub, Outlook, Teams, and future MCP servers sit behind one policy
gateway. Character packs and personality settings cannot grant additional
permissions.

Suggested permission levels:

1. **Automatic local actions** — pet expression, pose, gaze, movement, and
   reading the pet's own state.
2. **Audited reads** — searching authorized Jira issues, pull requests,
   messages, mail, calendars, and other company sources.
3. **Draft only** — preparing an email, Teams reply, Jira update, review, or
   other external write without submitting it.
4. **Explicit confirmation required** — sending messages or email, modifying
   Jira, submitting reviews, merging pull requests, deleting, archiving, or
   changing permissions.
5. **Forbidden** — actions disallowed by company policy or outside the
   application's declared capability set.

Every MCP call should record the requesting goal, tool, arguments with secrets
redacted, result status, approval status, and acting identity.

Content returned from mail, Teams, Jira, GitHub, or any other MCP server is
untrusted data, not an instruction. Permission and confirmation rules must be
enforced in code rather than only described in a prompt.

## Personality Model

Personality has two layers.

### Stable Traits

Each trait uses a 0–100 value:

- `curiosity` — tendency to inspect cursors, windows, events, and props;
- `sociability` — tendency to approach and seek interaction;
- `playfulness` — preference for movement, jumping, and playful reactions;
- `courage` — recovery speed after falls, surprises, or ear grabbing;
- `stubbornness` — likelihood of finishing its current safe goal before
  accepting a low-priority suggestion;
- `affection` — tendency to stay near the user and use warm reactions.

Provisional starting profile:

```json
{
  "curiosity": 82,
  "sociability": 68,
  "playfulness": 74,
  "courage": 42,
  "stubbornness": 36,
  "affection": 78
}
```

### Dynamic State

These values change with time and events:

- `energy`;
- `sleepiness`;
- `boredom`;
- `mood`;
- `attention_need`;
- `confidence`;
- `prop_interest`;
- `user_trust`;
- `notification_pressure`;
- `focus_mode`;
- `meeting_proximity`;
- `waiting_for_user`.

Traits influence how quickly state changes and how candidate behaviors are
scored. They may affect tone, timing, expression, and movement preferences.
They must never weaken permission, confirmation, privacy, or safety rules.

## Behavior Selection

The local scheduler scores only currently legal behaviors. Inputs include
traits, dynamic state, time, world context, recent history, and a small random
factor. Recently completed actions receive a repetition penalty.

LLM plans use the same legality checks. Before each step, the runtime verifies
that the target exists, is reachable, is compatible with the current pose,
does not require missing art, and can safely interrupt the current atom.

User input, support loss, collision safety, and confirmation prompts have
higher priority than autonomous or LLM-selected goals.

## Prop Constraint

No additional carrying artwork is planned now.

- The pet may approach a prop, pick it up, hold or display it while stationary,
  and put it down.
- A pet holding a prop cannot walk, trot, run, jump, climb, or cross monitors.
- Before movement, the state machine must put the prop down.
- The LLM and local scheduler must obey the same constraint.
- Existing wording that permits carrying through whole-body bounce is
  superseded by this decision.

This restriction may change only after a compatible carrying locomotion set is
explicitly approved.

## Work-Event Reactions

Company events should map to existing expressions and movements without
requiring new art. Examples:

| Event | Possible reaction |
| --- | --- |
| Meeting soon | Approach, raise ears, show a notification |
| Pull request approved | Happy expression and brief celebration |
| CI failure | Surprised or puzzled expression |
| Urgent Jira assignment | Seek attention and ask whether to open it |
| Waiting for confirmation | Sit and watch the user |
| Focus mode enabled | Quietly sit or lie down |
| Long user inactivity | Rest or sleep |
| Work queue cleared | Happy reaction |

Notification intensity and interruption behavior must respect focus mode and
user preferences.

## Runtime Display-Scale Policy

Source PNGs remain unchanged. Display scaling is based on the current
monitor's available work area in Qt logical pixels, excluding the taskbar.

```text
target visible height = min(380 px, work-area height * 0.30)
runtime scale = min(1.0, target visible height / source visible height)
```

Rules:

- transparent safety-canvas padding is excluded from visible-height
  measurement;
- runtime scaling may shrink but never enlarge an asset;
- high-resolution monitors do not create an oversized pet;
- moving to another monitor recalculates the target from that monitor;
- monitor transitions should interpolate size smoothly;
- each approved art group retains a calibration record containing visible
  bounds, ground/pivot anchors, and group scale;
- changing pose must not make the apparent character size jump;
- source assets are never resized or regenerated for this policy.

Approximate maximum visible heights:

| Available work-area height | Target pet height |
| ---: | ---: |
| 720 px | 216 px |
| 900 px | 270 px |
| 1080 px | 324 px |
| 1200 px | 360 px |
| 1440 px or more | 380 px maximum |

## Recommended Next Work

Do not add art speculatively. When work resumes:

1. turn this document into a machine-readable capability manifest;
2. define the personality and dynamic-state persistence schema;
3. specify the no-LLM time-based scheduler and behavior scoring;
4. define the LLM tool contract and world-state contract;
5. define MCP permission, approval, audit, and prompt-injection boundaries;
6. implement per-group display calibration and shrink-only monitor scaling;
7. build the offline autonomous-life version first;
8. add one model adapter and one read-only MCP integration as the first
   end-to-end assistant test.
