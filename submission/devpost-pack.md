# Devpost submission pack — CrewKit (Kiroween 2026)

Paste-ready. Replace the two `<...>` placeholders after the repo is
public and the video is uploaded to Devpost/YouTube.

---

**Project name:** CrewKit

**Tagline:** Spec in, checked crew out — a spec-driven skeleton that
turns a one-page spec into a planner / builder / checker agent crew
where nothing ships unverified.

**Category:** Skeleton Crew

**Repo:** https://github.com/qiqii90/crewkit

**Demo video:** <DEMO VIDEO URL> (also in the repo at
`demo/crewkit-demo.mp4`, 66 seconds, real CLI output — no mock-ups)

---

## Inspiration

Every new agent project starts from a blank folder: the same agent
loop, the same role plumbing, the same "who checks the output?"
question, rebuilt by hand — and usually answered badly, because nobody
checks. Solo builders burn their first days on scaffolding instead of
their idea, and ship crews with no verification step at all. CrewKit
exists so the verification step is the foundation, not an afterthought.

## What it does

You write one page of spec — the problem, the inputs, the outputs, the
rules. CrewKit assembles a three-role crew around it:

- **Planner** — reads the spec and produces an ordered task list, one
  acceptance check per task. It refuses to plan from an incomplete
  spec, and refuses any task that has no acceptance check.
- **Builder** — executes one task at a time and writes its work product
  as a file artifact. It can never mark its own work done.
- **Checker** — verifies each artifact by *re-deriving the result
  independently* (a recount through a different command), never by
  trusting the builder's numbers. Only the checker can pass a task; a
  failed check stops the run with a quoted reason.

Handover is by file, not by chat: every run leaves an audit trail
(`board.json`, per-task artifacts, `RUN-LOG.md` with every verdict).

The proof app that ships and runs today is **RepoSentry**: point the
crew at any local git repository and it produces a triage report —
inventory, change hotspots, debt-marker scan, commit activity, and
review-first notes — with every number in the report verified twice.

## How we built it

- **Specs first (Kiro, day 1).** The skeleton concept spec, the
  steering pack (crew working rules: roles, contract, hard safety
  limits), the spec-drift hook definition, and both proof-app specs
  were authored as Kiro artifacts under `/.kiro/` — committed on
  purpose, because they are the record of how this project was built
  with Kiro. A Kiro CLI session cross-validated all five documents
  against the steering contract and found five real gaps; the fixes
  shaped the design (most visibly: acceptance checks are now enforced
  by the planner in code).
- **The core (sprint, 3 Dec).** A dependency-free Python core
  (`crewkit/`): spec parser, file-backed task board, the three roles,
  a runner, and a CLI (`python3 -m crewkit plan|run`). Six smoke tests
  cover the contract — including the planner's refusals and a full
  RepoSentry run on a sample repo.
- **RepoSentry by spec.** The app is five task definitions written
  against its one-page spec. Where the sprint narrowed scope (local
  git repo instead of the GitHub MCP feed), the spec was amended *in
  writing first* — the steering rule is that the spec is the referee,
  so the amendment is in `apps/reposentry/SPEC.md` for anyone to read.
- **QuizCrew, honestly.** The second proof app is spec-complete but
  was not built in the sprint; its README says so plainly. We chose
  one app that genuinely runs over two that don't.

## Challenges we ran into

- The original day-by-day plan slipped, leaving a one-night sprint
  before the deadline. The fix was cutting scope in the open: core +
  one proof app, documented in `BUILD-LOG.md`.
- Making the checker *actually* independent: the first instinct is to
  assert the builder's numbers; instead every check re-derives them
  through a different git code path (ls-tree vs ls-files, --raw log
  vs --name-only, git grep vs file scan), so a builder bug can't
  rubber-stamp itself.
- Keeping the demo honest: the video is rendered from a captured real
  terminal session — tests, plan, run, and the generated report —
  not from mock-ups.

## Accomplishments that we're proud of

- A spec really does become a running, checked crew in one command,
  with zero dependencies beyond Python and git.
- Every shipped number traces to a checker pass — the skeleton's
  central promise, kept mechanically rather than rhetorically.
- The repo tells the truth about itself, including the parts that
  aren't finished.

## What we learned

Spec-driven development pays off most at the contract level: writing
"the builder may never mark its own work done" into steering on day 1
is what made the sprint build small, testable, and honest. Verification
is cheap when it's designed in and expensive when it's bolted on.

## What's next for CrewKit

- QuizCrew built from its spec — the skeleton's versatility test —
  starting with the local document feed (PDF text extraction) the
  day-1 review identified as the missing skeleton capability.
- RepoSentry wired to the GitHub MCP feed, so the same crew drafts
  real issue labels and duplicate links behind a human approval step.
- The spec-drift hook as an executable Kiro agent hook, per the
  definition in `/.kiro/hooks/spec-drift-check.md`.

## Built with

Python (standard library only), git, Kiro (specs, steering, hooks,
CLI cross-validation), ffmpeg + Pillow (demo rendering from a real
terminal capture).

---

## Submission checklist

- [ ] Push repo to GitHub (public) — see handoff notes for the
      CONNECT-tunnel push steps on this machine
- [ ] Upload `demo/crewkit-demo.mp4` and paste the video URL above
- [ ] Paste the repo URL above
- [ ] Paste the sections above into the Devpost form
- [ ] Confirm `/.kiro` is present in the public repo (disqualification
      trap if missing)
- [ ] Submit before **5 Dec 2026, 05:00 WIB**
