# CrewKit

**A spec-driven skeleton that turns a one-page spec into a small crew of cooperating agents.**

CrewKit is a reusable foundation for building agent crews without starting from zero each time. You write one page of spec — the problem, the inputs, the outputs, the rules — and CrewKit assembles a three-role crew around it: a **planner** that breaks the work into checked steps, a **builder** that does the work, and a **checker** that verifies every output against the spec before anything ships. The skeleton ships with the Kiro wiring pre-installed: specs that generate the crew, steering docs that enforce the crew architecture, hooks that automate testing and spec-drift checks, and MCP connections for the tools the crew needs. It is proven by two distinct applications built from it by spec alone: **RepoSentry** (a GitHub triage crew for solo maintainers) and **QuizCrew** (a study crew that turns a syllabus PDF into daily quizzes and summary cards).

## Status

**In build** — Kiroween 2026 entry, Skeleton Crew category. Scaffold laid down 20 Nov 2026; internal submission target 3 Dec 2026.

## Layout

```text
/.kiro/            Specs, hooks, and steering that generate and govern the crews.
                   This directory is committed on purpose: it is the evidence of
                   how this project was built with Kiro.
  specs/           One folder per spec (the skeleton itself + one per proof app)
  hooks/           Automations the crews run (test-on-save, spec-drift, changelog)
  steering/        The crew's working rules and architecture constraints
/apps/
  reposentry/      Proof app A — GitHub issue/PR triage crew
  quizcrew/        Proof app B — syllabus PDF → daily quiz + summary cards crew
```

## How it will run (target)

```bash
git clone <this repo>
# open in Kiro, pick a spec under /.kiro/specs, run the crew
```

One-command local setup lands with the skeleton core build (see `/.kiro/specs/crewkit-skeleton/spec.md`).

## Licence

MIT — see `LICENSE`.
