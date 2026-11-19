# Hook (definition stub) — Spec-Drift Check

Status: stub, defined 20 Nov 2026. The executable hook file lands with the
hooks pack build on 23 Nov per the build plan; this document is the contract
it must implement.

## What it automates

Crews drift: the builder changes a behaviour, the spec still describes the
old one, and three tasks later nobody knows which is true. This hook watches
for that. Whenever a file under a crew-generated app (`apps/*/src/**`) or the
skeleton core changes, the hook compares the change against the app's active
spec (`apps/*/SPEC.md` or the relevant folder in `/.kiro/specs/`):

- If the change alters a public behaviour the spec describes (an output
  format, a user-visible flow, a named tool call), and the spec was **not**
  updated in the same change set, the hook flags a **drift note**.
- A drift note is appended to the app's `DRIFT.md` with: the file changed,
  the spec section it contradicts, and the diff summary. The checker is
  required to clear or confirm every drift note before the task can pass.

## Trigger

File save / change-set completion inside the workspace (Kiro agent hook,
`fileEdited` event family), scoped to `apps/**` and the skeleton core paths.

## Inputs / outputs

- **In:** the change set (files + diffs), the active spec for the affected
  app.
- **Out:** either silence (no drift) or one appended entry in the app's
  `DRIFT.md`. The hook never edits the spec and never blocks the save — it
  flags; humans and the checker decide.

## Failure behaviour

If the spec cannot be found or parsed, the hook writes a `DRIFT.md` entry
saying so instead of failing silently — an uncheckable change is itself
drift.

## Why this hook earns its place

It turns "spec-driven" from a claim into a mechanism: the spec stays the
referee (see `/.kiro/steering/crew-working-rules.md`) because something is
actively watching for the moment code and spec stop agreeing. In the demo,
this is the hook that fires live when a behaviour changes mid-build.

## Sibling hooks (defined in the 23 Nov hooks pack)

- **Test-on-save** — runs the affected app's test suite on every source save;
  a red suite blocks the checker's pass.
- **Changelog-on-change** — appends a dated, one-line entry to the app's
  `CHANGELOG.md` for every checker-passed task, generated from the task list
  so the changelog can never claim work that was not verified.
