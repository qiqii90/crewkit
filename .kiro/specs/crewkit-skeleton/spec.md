# Spec v0 — CrewKit Skeleton (concept spec)

Status: v0 concept, written 20 Nov 2026. Splits into requirements / design /
tasks on 21 Nov per the build plan.

## Problem

Every new agent project starts from a blank folder: the same agent loop, the
same role plumbing, the same "who checks the output?" question, rebuilt by
hand and usually answered badly (nobody checks). Solo builders — the people
most likely to ship with AI agents — burn their first days on scaffolding
instead of their actual idea, and ship crews with no verification step at
all.

## Users

- **Solo builders and indie hackers** who want a small agent crew for a
  specific job (triage, study help, content ops) without designing an agent
  framework first.
- **Small OSS maintainers and students** — the audiences of the two proof
  apps — who use a crew without ever seeing the skeleton underneath.

## What the skeleton provides

Given a one-page app spec (problem, inputs, outputs, named tools, rules),
CrewKit assembles a working crew of three cooperating agents:

- **Planner** — turns the app spec into an ordered task list, one acceptance
  check per task.
- **Builder** — executes tasks using only the tools/MCP servers the spec
  names; produces the work product (code, triage actions, quiz items).
- **Checker** — verifies every output against the spec and acceptance checks;
  passes, or returns it with a quoted reason. Nothing ships unpassed.

Pre-installed in every generated crew:

- The steering pack (`/.kiro/steering/`) — roles, contract, safety limits.
- The hooks pack (`/.kiro/hooks/`) — test-on-save, spec-drift check,
  changelog-on-change.
- MCP wiring points (GitHub, docs/Context7) declared in the spec, connected
  at crew assembly time.
- A shared dashboard shell ("control room") that shows the crew's task list,
  per-task status, checker verdicts, and run log.

## The planner / builder / checker contract

| | Planner | Builder | Checker |
|---|---|---|---|
| **Takes in** | The app spec | One task + its acceptance check | Builder output + spec + acceptance check |
| **Hands over** | Ordered task list | Work product + evidence (tests, diffs, logs) | Pass, or fail with a quoted reason |
| **May never** | Write product code | Mark its own work done; use unnamed tools | Pass work it did not verify |

Handover is by file, not by chat: task list, work product, and verdicts are
written into the app folder so any run can be audited and resumed.

## Inputs / outputs

**Inputs:** one app spec (Markdown, one page: problem, users, inputs,
outputs, tools, rules); optional MCP server declarations; the steering pack.
**Outputs:** a runnable crew (agent definitions + runner), a dashboard view
of its work, an audit log of tasks/verdicts/external calls, and the app's own
work product.

## Proof obligations (Skeleton Crew category)

The skeleton only counts as proven when two distinct apps exist in this repo,
each built from the skeleton by spec alone:

- `apps/reposentry/` — GitHub triage crew (spec: `apps/reposentry/SPEC.md`)
- `apps/quizcrew/` — syllabus-to-quiz crew (spec: `apps/quizcrew/SPEC.md`)

If an app needs a skeleton change, the change goes into the skeleton and the
other app is re-run against it — that loop is the versatility evidence.

## Non-goals for v1

- No multi-machine/distributed crews; one local runner.
- No autonomous outside-world actions without the human approval step.
- No general agent framework ambitions — three roles, one contract, done well.

## Success measures

- A new app goes from one-page spec to a running, checked crew in one
  sitting, with zero skeleton code edited by hand.
- Every shipped output in both proof apps traces to a checker pass.

## Status update (2026-12-03)

Both proof obligations above are met. RepoSentry runs end-to-end in
local mode (its spec carries the written amendment), and QuizCrew
runs end-to-end in local Markdown mode (likewise amended in writing
first). When the skeleton gained a tamper-demo mode and a new console
in sprint 2, both apps were re-run against the changed skeleton and
pass — the versatility loop this spec describes, exercised for real.
11 tests cover the contract, both apps, and the checker's failure
path.
