# Steering — Crew Working Rules

These rules govern every crew CrewKit assembles, including the crew that builds
CrewKit itself. They are steering, not suggestions: a crew run that breaks them
is a failed run, and the checker must reject its output.

## The three roles, and only these three

1. **Planner** — reads the spec, breaks the job into an ordered task list with
   an explicit acceptance check per task. The planner never writes product
   code and never talks to external services.
2. **Builder** — executes one task at a time from the planner's list. The
   builder may use tools and MCP servers, but only the ones the spec names.
   The builder never marks its own work as done.
3. **Checker** — verifies each builder output against the spec and the task's
   acceptance check: runs the tests, diffs behaviour against the spec text,
   and either passes the task or sends it back with a specific, quoted reason.
   Only the checker can mark a task done.

No role may impersonate another. If a job needs a fourth capability, the
planner escalates to the human instead of inventing a role.

## The contract

- **Spec first.** No building before a spec exists in `/.kiro/specs/` and the
  planner has derived a task list from it. Vibe-coded additions are rejected
  by the checker on sight.
- **One task in flight per builder.** Finish, get checked, then move on.
- **Evidence over claims.** Every "done" carries proof: a test result, a
  command output, a screenshot, or a file diff. "It works" is not evidence.
- **Spec is the referee.** When builder output and spec disagree, the spec
  wins — or the human amends the spec first, in writing, in the spec file.
  Silent drift is what the spec-drift hook exists to catch.

## Safety rules (hard limits)

- No crew acts on the outside world (posting, merging, paying, messaging)
  without a checker pass **and** a human approval step in the loop.
- No secrets in specs, prompts, logs, or commits. Credentials come from the
  environment at run time, never from files in this repo.
- Destructive operations (delete, overwrite, force-push) are out of scope for
  the builder role entirely; they are human-only.
- Every external call is logged with its input and output so a run can be
  audited after the fact.

## House style

- Plain language in specs and user-facing text; jargon gets translated inline
  the first time it appears.
- Small files, one responsibility each; a new app is a new folder, never a
  branch of special cases inside an existing app.
- Both proof apps share the CrewKit dashboard shell; visual identity lives in
  the shell, app logic never reaches into it.

## Why this steering doc exists

Kiroween judges score how steering shaped the build. This file is the crew
architecture in one page: roles, contract, and limits that every spec in this
repo inherits. Changes to it are made deliberately, by the human, and noted
in `BUILD-LOG.md`.
