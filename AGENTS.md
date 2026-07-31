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
- The desktop-pet project is in active development.
- Significant effort is currently going into drawing and preparing individual character parts.
- The owner wants a complete, high-quality result and does not want the project reduced to a shortcut MVP.
- Future updates should add concrete asset specifications, approved dimensions, pivots, layer order, and naming rules as they become known.

## Next Step
Inspect the existing asset files and document the actual current production standard before generating or modifying more parts. Add those details under `docs/ASSET_SPEC.md`, then keep that document synchronized with implementation changes.
