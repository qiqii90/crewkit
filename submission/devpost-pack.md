# Devpost submission pack — CrewKit (Kiroween 2026)

Paste-ready. The repo is public (URL below); the demo video lives on
the Devpost project page.

---

**Project name:** CrewKit

**Tagline:** Spec in, checked crew out — a spec-driven skeleton that
turns a one-page spec into a planner / builder / checker agent crew
where nothing ships unverified.

**Category:** Skeleton Crew

**Repo:** https://github.com/qiqii90/crewkit

**Demo video:** see the Devpost project page (also in the repo at
`demo/crewkit-demo.mp4`, under 3 minutes, real CLI output — no
mock-ups)

**Kiro Crew app:** CrewKit *is* a Kiro Crew app — the planner /
builder / checker crew architecture is defined by the Kiro specs and
steering committed under `/.kiro/` in this repo, and the complete
crew source is here: https://github.com/qiqii90/crewkit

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

The skeleton is proven by **two different apps that both run
end-to-end today, on the same unmodified skeleton**:

- **RepoSentry** — point the crew at any local git repository and it
  produces a triage report: inventory, change hotspots, debt-marker
  scan, commit activity, and review-first notes, with every number
  in the report verified twice through independent recounts.
- **QuizCrew** — point the crew at any Markdown study document and
  it produces a study set: a summary card, multiple-choice and
  fill-in-the-blank questions composed only from what the document
  itself states, and an answer key — with every answer re-grounded
  in the source text by the checker before the quiz ships.

And the verification is itself verifiable: run any app with
`--simulate-tamper` and the builder's output is deliberately
altered — the checker catches the mismatch, the run stops with
`CHECK: FAIL`, and the exit code is 1. A checker that has never
failed anything is a rubber stamp; ours is filmed failing, on
purpose, in the demo.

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
  a runner, and a CLI (`python3 -m crewkit plan|run`) with a wrapped,
  coloured console (plain when piped). Eleven tests cover the
  contract — the planner's refusals, full runs of both proof apps,
  determinism, and the checker's failure path.
- **RepoSentry by spec.** The app is five task definitions written
  against its one-page spec. Where the sprint narrowed scope (local
  git repo instead of the GitHub MCP feed), the spec was amended *in
  writing first* — the steering rule is that the spec is the referee,
  so the amendment is in `apps/reposentry/SPEC.md` for anyone to read.
- **QuizCrew by spec (sprint 2, same evening).** The second proof
  app, built the same way: five task definitions against its one-page
  spec, with its scope change (a local Markdown document feed instead
  of the PDF feed the day-1 review flagged as the missing skeleton
  capability) amended into `apps/quizcrew/SPEC.md` *before* the
  build. Its checker enforces the spec's core rule mechanically —
  no question ships unless its answer is grounded in the source.
  When the skeleton then gained the tamper demo and the new console,
  **both apps were re-run against the changed skeleton** and pass:
  the versatility loop the skeleton spec demands, exercised for real.

## Challenges we ran into

- The original day-by-day plan slipped, leaving two sprints in one
  night before the deadline. The fix was cutting scope in the open —
  each cut written into the app's spec first, never silently —
  documented in `BUILD-LOG.md`.
- Making the checker *actually* independent, twice over: for
  RepoSentry every check re-derives the builder's numbers through a
  different git code path (ls-tree vs ls-files, --raw log vs
  --name-only, git grep vs file scan); for QuizCrew the checker
  re-extracts the terms and facts from the source with a second
  implementation and refuses any answer it cannot ground verbatim.
  A builder bug can't rubber-stamp itself in either app.
- Keeping the demo honest: the video is rendered from a captured real
  terminal session — tests, both app runs, and the tamper moment
  where the checker fails a run on purpose — not from mock-ups.

## Accomplishments that we're proud of

- A spec really does become a running, checked crew in one command,
  with zero dependencies beyond Python and git — proven by two
  genuinely different apps (a git triage crew and a study crew) on
  one unmodified skeleton.
- Every shipped number *and every shipped answer* traces to a
  checker pass — the skeleton's central promise, kept mechanically
  rather than rhetorically.
- The checker demonstrably fails bad work: the `--simulate-tamper`
  demo mode exists so anyone can watch it happen in one command.
- The repo tells the truth about itself, including the parts that
  aren't finished.

## What we learned

Spec-driven development pays off most at the contract level: writing
"the builder may never mark its own work done" into steering on day 1
is what made the sprint build small, testable, and honest. Verification
is cheap when it's designed in and expensive when it's bolted on.

## What's next for CrewKit

- QuizCrew's original input: a local PDF document feed (text
  extraction), so the crew runs the spec exactly as day 1 wrote it —
  plus the exam-date scheduling and weak-unit tracking the spec
  already describes.
- RepoSentry wired to the GitHub MCP feed, so the same crew drafts
  real issue labels and duplicate links behind a human approval step.
- The spec-drift hook as an executable Kiro agent hook, per the
  definition in `/.kiro/hooks/spec-drift-check.md`.
- A third proof app from a spec nobody on the crew has seen before —
  the skeleton's real versatility exam.

## Built with

Python (standard library only), git, Kiro (specs, steering, hooks,
CLI cross-validation), ffmpeg + Pillow (demo rendering from a real
terminal capture).

---

## Submission checklist

- [x] Repo public on GitHub: https://github.com/qiqii90/crewkit
- [x] `/.kiro` present at the repo root (disqualification trap if
      missing) — specs, steering, hooks, and an index
- [x] Both proof apps run end-to-end; 11 tests pass
- [ ] Upload `demo/crewkit-demo.mp4` to YouTube and link it on the
      Devpost project page
- [ ] Paste the sections above into the Devpost form
- [ ] Submit before **5 Dec 2026, 05:00 WIB**
