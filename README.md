# CrewKit

**A spec-driven skeleton that turns a one-page spec into a small crew of cooperating agents.**

CrewKit is a reusable foundation for building agent crews without starting from zero each time. You write one page of spec — the problem, the inputs, the outputs, the rules — and CrewKit assembles a three-role crew around it: a **planner** that breaks the work into checked steps, a **builder** that does the work, and a **checker** that verifies every output against the spec before anything ships. The skeleton ships with the Kiro wiring pre-installed: specs that generate the crew, steering docs that enforce the crew architecture, hooks that automate testing and spec-drift checks, and MCP connections for the tools the crew needs. It is proven by two distinct applications built from it by spec alone: **RepoSentry** (a GitHub triage crew for solo maintainers) and **QuizCrew** (a study crew that turns a study document into a source-checked quiz and summary card). Both run end-to-end today, on the same unmodified skeleton.

## Status

**Working** — Kiroween 2026 entry, Skeleton Crew category. Scaffold laid
down 20 Nov 2026; the runnable core and the RepoSentry proof app were
built in a sprint on 3 Dec 2026, and QuizCrew was built to fully
running in a second sprint the same evening (spec amended in writing
first, per steering). All 11 tests pass.

## Architecture

One skeleton, two crews. The skeleton never changes between apps —
only the spec and the app's task definitions differ.

```mermaid
flowchart TD
    SPEC["One-page spec<br/>(apps/*/SPEC.md)"] --> PLAN["Planner<br/>task list, one acceptance check per task"]
    PLAN --> BUILD["Builder<br/>one task at a time, file artifacts"]
    BUILD --> CHECK{"Checker<br/>re-derives every result independently"}
    CHECK -->|pass| DONE["Task passed<br/>(only the checker can do this)"]
    CHECK -->|fail| STOP["Run stops<br/>with a quoted reason"]
    SKELETON["CrewKit skeleton<br/>crewkit/ — spec parser, board,<br/>planner / builder / checker, runner, CLI"]
    SKELETON -. assembles .-> PLAN
    DONE --> RS["Proof app A: RepoSentry<br/>git repo → triage report"]
    DONE --> QC["Proof app B: QuizCrew<br/>Markdown doc → checked quiz"]
```

```text
                    one-page spec (SPEC.md)
                            |
              +-------------+-------------+
              |      CrewKit skeleton     |
              |  planner -> builder ->    |
              |  checker (re-derives,    |
              |  never trusts)            |
              +-------------+-------------+
                            |
              +-------------+-------------+
              |                           |
     RepoSentry (proof A)        QuizCrew (proof B)
     local git repo in           Markdown document in
     triage REPORT.md out        QUIZ.md out
     every number recounted      every answer re-grounded
```

## Layout

```text
/.kiro/            Specs, hooks, and steering that generate and govern the crews.
                   This directory is committed on purpose: it is the evidence of
                   how this project was built with Kiro.
  README.md        Index of this directory: what is here and why
  specs/           The skeleton concept spec (each proof app's own spec
                   lives with the app, in apps/*/SPEC.md)
  hooks/           Hook definitions the crews run under (spec-drift)
  steering/        The crew's working rules and architecture constraints
/apps/
  reposentry/      Proof app A — GitHub issue/PR triage crew (runs, local mode)
  quizcrew/        Proof app B — study document → checked quiz crew (runs, local mode)
/crewkit/          The runnable skeleton core: spec parser, task board,
                   planner / builder / checker, runner, CLI, console output
/tests/            Tests for the core contract, both proof apps, and the
                   checker's failure path (tamper demo)
/demo/             Demo video (terminal walkthrough of a real run)
```

## How it runs

No dependencies beyond Python 3.10+ and git. From the repo root:

```bash
# see the planner's task list for an app spec (builds nothing)
python3 -m crewkit plan apps/reposentry

# run the crew: plan -> build -> check, one task at a time
python3 -m crewkit run apps/reposentry --target /path/to/any/git/repo

# the second proof app, same skeleton, different spec
python3 -m crewkit run apps/quizcrew --target README.md

# prove the checker really checks: deliberately alter one builder
# output and watch the run fail (CHECK: FAIL, exit code 1)
python3 -m crewkit run apps/quizcrew --target README.md --simulate-tamper

# run the tests
python3 -m unittest discover -s tests -v
```

A run writes its full audit trail to `apps/<app>/runs/latest/`:
`board.json` (the shared task board), one JSON artifact per task,
`RUN-LOG.md` with every checker verdict, and the final product
(`REPORT.md` for RepoSentry, `QUIZ.md` for QuizCrew).
Exit code is 0 only if every task passed its checker. Terminal
output wraps at 88 columns and is coloured on a TTY (green PASS,
red FAIL); piped output stays plain.

## How the spec becomes a crew

1. **The spec** — one page of Markdown per app (`apps/*/SPEC.md`), with
   the sections the steering contract requires: problem, inputs,
   outputs, rules. The planner refuses to plan from an incomplete spec.
2. **The planner** (`crewkit/agents.py`) reads the spec and the app's
   task definitions and produces the ordered task list on the board —
   one acceptance check per task, or it refuses to plan.
3. **The builder** executes one task at a time and writes its work
   product as a JSON artifact. It can never mark its own work done.
4. **The checker** verifies each artifact by *re-deriving the result
   independently* (a different git command, a recount) — never by
   trusting the builder's numbers — and is the only role that can pass
   a task. A failed check stops the run with a quoted reason.

## How Kiro was used

Honest version, because Kiroween judging weighs this:

- **Day 1 (20 Nov)** — the repo scaffold, the steering pack
  (`/.kiro/steering/crew-working-rules.md`), the skeleton concept spec
  (`/.kiro/specs/crewkit-skeleton/spec.md`), the spec-drift hook
  definition (`/.kiro/hooks/spec-drift-check.md`), and both proof-app
  specs were authored as Kiro artifacts: specs and steering designed to
  be consumed by Kiro's spec-driven workflow. A Kiro CLI session then
  cross-validated all five documents against the steering contract and
  found five real gaps (missing acceptance checks, a missing build log,
  a skeleton capability QuizCrew needs) — all recorded in
  `BUILD-LOG.md`. That review shaped the design: it is why every task
  in the shipped core *must* carry an acceptance check.
- **Sprint (3 Dec)** — the runnable core (`crewkit/`), the RepoSentry
  crew, and the tests were implemented directly against those committed
  specs, following the steering contract (three roles, file-based
  handover, evidence over claims). Where the sprint narrowed scope —
  RepoSentry running against a local git repo instead of the GitHub
  MCP feed — the change was written into the app spec *first* (see the
  sprint amendment in `apps/reposentry/SPEC.md`), per the steering rule
  that the spec is the referee. No Kiro interactions beyond the above
  are claimed; in particular the sprint code was not generated by a
  Kiro spec-mode run, and this README does not pretend otherwise.
- **Sprint 2 (3 Dec, evening)** — QuizCrew built to fully running
  against its spec, again with the scope change written into the spec
  first (local Markdown mode instead of a PDF feed — the day-1
  review's finding 4). The skeleton itself gained two things the demo
  needed — a `--simulate-tamper` mode that proves the checker catches
  fabricated output, and a wrapped, coloured console — and, per the
  skeleton spec's own versatility loop, **both proof apps were re-run
  against the changed skeleton** and pass. Same honesty rule as the
  first sprint: this code was implemented directly against the
  committed Kiro specs and steering, not generated by a Kiro spec-mode
  run, and nothing here claims otherwise.
- **What Kiro would do next** — the specs are in Kiro's format on
  purpose: the PDF document feed QuizCrew's original spec assumes,
  and the executable version of the spec-drift hook defined in
  `/.kiro/hooks/`, are the designed next steps.

## Licence

MIT — see `LICENSE`.
