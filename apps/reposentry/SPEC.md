# Spec draft — RepoSentry (proof app A)

One-page spec, draft written 20 Nov 2026. This is the only input the
RepoSentry crew gets: it is built from the CrewKit skeleton by this spec
alone on 24 Nov per the build plan.

## Problem

A solo open-source maintainer with a popular repo drowns in incoming issues
and pull requests: duplicates, missing reproduction info, stale threads, and
real bugs buried in the noise. Triage eats the hours that should go to
fixing. Most maintainers either burn out or let the queue rot.

## Users

Solo maintainers and 2–3 person OSS teams with an active GitHub repo and no
dedicated triage help.

## The crew (assembled by CrewKit from this spec)

- **Planner** — scans the repo's open issues/PRs and sorts the work into a
  task list: classify, dedupe, request-info, escalate.
- **Builder** — does the triage work per task: applies the classification,
  drafts labels, links likely duplicates, drafts a polite request for the
  missing reproduction info.
- **Checker** — verifies every action against this spec before it lands: is
  the duplicate link actually the same bug? Is the label right? Nothing is
  posted or applied without a checker pass and the maintainer's approval
  step.

## Inputs

- A GitHub repository (issues + PRs), reached through the GitHub MCP server.
- The maintainer's labelling scheme and triage rules (defaults in this spec:
  bug / enhancement / question / duplicate / needs-repro).

## Outputs

- A triage board in the shared CrewKit dashboard: every open item classified,
  with the crew's evidence (the matching duplicate, the missing info, the
  relevant code area).
- Draft actions for the maintainer to approve in one click each: labels,
  duplicate links, request-info comments. The crew drafts; the human sends.

## Rules

- Read-only until the approval step — the crew never posts, labels, or
  closes anything on its own.
- Every classification carries its reason in one sentence; no bare labels.
- Items the crew cannot classify with evidence are escalated to the
  maintainer, never guessed.

## Out of scope (v1)

- No code review of PR diffs (triage only), no auto-closing, no other
  forges (GitHub only).
