# /.kiro — how this project was built with Kiro

This directory is committed on purpose: it is the record of how
CrewKit was designed and governed with Kiro, and the Kiro Crew
architecture the submission is built on. Nothing in here claims a
Kiro interaction that did not happen (see the root README's "How
Kiro was used" for the plain version).

## Contents

- `specs/crewkit-skeleton/spec.md` — the skeleton concept spec:
  what CrewKit provides, the planner / builder / checker contract,
  and the proof obligations (two distinct apps, built by spec alone)
  that the Skeleton Crew category demands. Both obligations are now
  met: `apps/reposentry/` and `apps/quizcrew/` run end-to-end on the
  unmodified skeleton.
- `steering/crew-working-rules.md` — the steering pack every crew in
  this repo inherits: the three roles and only these three, the
  contract (spec first, one task in flight, evidence over claims,
  spec is the referee), and the hard safety limits. The shipped code
  enforces this file mechanically — the planner refuses tasks without
  acceptance checks, the builder can never mark its own work done,
  and only the checker can pass a task.
- `hooks/spec-drift-check.md` — the spec-drift hook definition: the
  contract an executable Kiro agent hook must implement so that
  "spec-driven" is a mechanism, not a claim. (Definition, as labelled
  in the file; the executable hook is future work.)

## The app specs

Each proof app's one-page spec lives with the app, in the format this
directory defines — problem, inputs, outputs, rules — and is the only
input its crew gets:

- `apps/reposentry/SPEC.md` (+ its written sprint amendment: local mode)
- `apps/quizcrew/SPEC.md` (+ its written sprint amendment: local Markdown mode)

Amendments are written into the spec *before* the build they change,
per the steering rule that the spec is the referee.

## The Kiro Crew architecture

CrewKit is a Kiro Crew app: the crew — a **planner** that decomposes
a spec into checked tasks, a **builder** that executes one task at a
time, and a **checker** that independently re-derives every result
before passing it — is defined by the specs and steering in this
directory and implemented, dependency-free, in `crewkit/`. The full
crew source, both proof apps, tests, and a demo video are in this
repository: https://github.com/qiqii90/crewkit
