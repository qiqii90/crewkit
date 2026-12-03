# CrewKit

**A spec-driven skeleton that turns a one-page spec into a small crew of cooperating agents.**

CrewKit is a reusable foundation for building agent crews without starting from zero each time. You write one page of spec — the problem, the inputs, the outputs, the rules — and CrewKit assembles a three-role crew around it: a **planner** that breaks the work into checked steps, a **builder** that does the work, and a **checker** that verifies every output against the spec before anything ships. The skeleton ships with the Kiro wiring pre-installed: specs that generate the crew, steering docs that enforce the crew architecture, hooks that automate testing and spec-drift checks, and MCP connections for the tools the crew needs. It is proven by two distinct applications built from it by spec alone: **RepoSentry** (a GitHub triage crew for solo maintainers) and **QuizCrew** (a study crew that turns a syllabus PDF into daily quizzes and summary cards).

## Status

**Working** — Kiroween 2026 entry, Skeleton Crew category. Scaffold laid
down 20 Nov 2026; the runnable core and the RepoSentry proof app were
built in a sprint on 3 Dec 2026. QuizCrew remains spec-only for now (see
`apps/quizcrew/README.md` — stated plainly, not dressed up).

## Layout

```text
/.kiro/            Specs, hooks, and steering that generate and govern the crews.
                   This directory is committed on purpose: it is the evidence of
                   how this project was built with Kiro.
  specs/           One folder per spec (the skeleton itself + one per proof app)
  hooks/           Automations the crews run (test-on-save, spec-drift, changelog)
  steering/        The crew's working rules and architecture constraints
/apps/
  reposentry/      Proof app A — GitHub issue/PR triage crew (runs, local mode)
  quizcrew/        Proof app B — syllabus PDF → daily quiz + summary cards crew (spec only)
/crewkit/          The runnable skeleton core: spec parser, task board,
                   planner / builder / checker, runner, CLI
/tests/            Smoke tests for the core contract and a full RepoSentry run
/demo/             Demo video (terminal walkthrough of a real run)
```

## How it runs

No dependencies beyond Python 3.10+ and git. From the repo root:

```bash
# see the planner's task list for an app spec (builds nothing)
python3 -m crewkit plan apps/reposentry

# run the crew: plan -> build -> check, one task at a time
python3 -m crewkit run apps/reposentry --target /path/to/any/git/repo

# run the smoke tests
python3 -m unittest discover -s tests -v
```

A run writes its full audit trail to `apps/reposentry/runs/latest/`:
`board.json` (the shared task board), one JSON artifact per task,
`RUN-LOG.md` with every checker verdict, and the final `REPORT.md`.
Exit code is 0 only if every task passed its checker.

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
- **What Kiro would do next** — the specs are in Kiro's format on
  purpose: opening this repo in Kiro and running the QuizCrew spec
  through spec mode is the designed next step, and the spec-drift hook
  definition in `/.kiro/hooks/` is the contract its executable version
  must implement.

## Licence

MIT — see `LICENSE`.
