# Build Log — CrewKit

One entry per build day: what was done, which Kiro surface did it, and the
evidence. This log is part of the Kiro-usage write-up for the submission.

## 2026-11-20 — Day 1: scaffold

**Done**

- Repo scaffold created: MIT `LICENSE`, `README.md`, `.gitignore` (with an
  explicit guard comment: `/.kiro` must stay committed — the Kiroween
  disqualification trap), git identity `qiqii90 <segalacara1@gmail.com>`.
- `/.kiro` skeleton at repo root:
  - `steering/crew-working-rules.md` — the crew's working rules: three roles
    (planner / builder / checker), the handover contract, safety limits,
    house style.
  - `specs/crewkit-skeleton/spec.md` — concept spec v0 for the skeleton
    itself: problem, users, the planner/builder/checker contract table,
    inputs/outputs, proof obligations, success measures.
  - `hooks/spec-drift-check.md` — definition stub for the spec-drift hook
    (trigger, inputs/outputs, failure behaviour), plus its two sibling hooks
    (test-on-save, changelog-on-change) named for the 23 Nov hooks pack.
- Proof-app skeletons: `apps/reposentry/` and `apps/quizcrew/`, each with a
  one-page spec draft (`SPEC.md`) and a README stub.

**Kiro surface used: Kiro CLI (kiro-cli 3.5.0)**

- `kiro-cli whoami` verified the signed-in account (Google /
  segalacara1@gmail.com).
- A non-interactive `kiro-cli chat` session in this repo read all five spec
  documents and cross-validated them against the steering contract. It found
  real gaps — day-1 proof that the checker mindset works:
  1. Neither app spec defines **per-task acceptance checks**, which the
     steering contract and the skeleton spec both require.
  2. RepoSentry's builder duties name no **evidence format** for draft
     triage actions (contract requires work product + evidence).
  3. QuizCrew's checker verifies against the source PDF only; the contract
     requires verifying against **the spec and the acceptance check** too.
  4. The skeleton spec's inputs don't cover **local document feeds** (PDF),
     which QuizCrew needs — a skeleton capability to add, not an app hack.
  5. `BUILD-LOG.md` was referenced by the steering doc but didn't exist —
    closed by this file.

## 2026-12-03 — Sprint: runnable core + RepoSentry (local mode)

The day-by-day plan below slipped; on 3 Dec the remaining scope was cut
to what could genuinely run before the 5 Dec 05:00 WIB deadline, in this
order: core first, one proof app end-to-end, QuizCrew honestly deferred.

**Done**

- `crewkit/` core (Python stdlib only): spec parser (refuses specs
  missing problem/inputs/outputs/rules), file-backed task board,
  planner / builder / checker per the steering contract — the checker
  passes a task only after re-deriving its result independently, and a
  failed check stops the run. CLI: `python3 -m crewkit plan|run`.
  Day-1 finding 1 is now enforced in code: the planner rejects any task
  without an acceptance check.
- `apps/reposentry/` — the crew from its spec, in local mode (spec
  amended in writing first, per steering): five tasks (inventory,
  hotspots, debt scan, activity, report), each checked by an independent
  recount (ls-tree vs ls-files, --raw log vs --name-only, git grep vs
  file scan, rev-list vs log count). Full run against this repo: all
  five tasks passed; audit trail in `apps/reposentry/runs/latest/`.
- `tests/` — 6 smoke tests (spec parsing, planner refusals, board
  round-trip, checker contract, full RepoSentry run on a sample repo):
  all pass.
- QuizCrew: **not built**. README updated to say so plainly. Its spec
  still stands as the versatility test; day-1 finding 4 (the skeleton
  needs a local document feed) remains the known prerequisite.
- Demo video: `demo/crewkit-demo.mp4`, rendered from the real terminal
  output of the commands above.
- Submission pack: `submission/devpost-pack.md`.

## 2026-12-03 (evening) — Sprint 2: QuizCrew built, checker proven on film

Category targeting: Best Skeleton Crew, Best Demo, Best Kiro Crew App.
Order of the night: audit, second proof app, failure proof, polish,
tests, docs, new demo.

**Done**

- Username/link audit: `qiqii90` and
  `https://github.com/qiqii90/crewkit` confirmed in every file; the
  last "(link placeholder)" texts removed.
- `apps/quizcrew/` — the crew from its spec, in local Markdown mode
  (spec amended in writing first, per steering — the PDF feed is
  day-1 finding 4's missing skeleton capability; Markdown is the
  local document feed that exists). Five tasks (structure, terms,
  facts, quiz, assemble): the builder extracts the document's outline,
  the terms it defines, and the facts it states, then composes a quiz
  into `QUIZ.md`; the checker re-derives every extraction with a
  second implementation and grounds every answer in the source
  verbatim. Full run against this repo's README: all five tasks
  passed (12 terms, 7 facts, 15 questions). Sample output committed.
  The sprint-1 line above ("QuizCrew: not built") is superseded by
  this entry.
- `--simulate-tamper` demo mode in the core runner: one builder
  output is deliberately altered (a fabricated definition for
  QuizCrew, an inflated file count for RepoSentry) and the checker
  catches it — `CHECK: FAIL`, exit 1. Covered by tests for both apps.
- CLI console (`crewkit/output.py`): output wraps at 88 columns;
  PLAN/BUILD/CHECK labels and PASS/FAIL are ANSI-coloured on a TTY,
  plain when piped (`NO_COLOR` respected, `CREWKIT_FORCE_COLOR` for
  the demo capture).
- `tests/` — 11 tests, all pass: the original 6 plus QuizCrew's full
  run, determinism (two runs, byte-identical QUIZ.md), and the three
  tamper scenarios.
- Skeleton changed => both apps re-run against it, per the skeleton
  spec's versatility loop: both pass.
- `/.kiro/README.md` added: an index of the Kiro artifacts and the
  Kiro Crew architecture; skeleton spec carries a status addendum
  (both proof obligations met).
- README gained the architecture diagram (Mermaid + ASCII);
  submission pack rewritten: both apps run, tamper proof featured,
  Kiro Crew App context with the repo link.
- Demo video re-rendered from a fresh real capture: tests, RepoSentry
  run, QuizCrew run, and the tamper moment.

**Next (per the day-by-day plan)**

- **21 Nov — Specs day:** fix findings 1–4 above; split the skeleton spec
  into requirements / design / tasks in Kiro spec mode; steering docs v1
  (crew architecture, safety, house style as separate docs).
- 22 Nov — Skeleton core build via Kiro spec mode (agent loop, 3 role
  agents, config, dashboard shell).
- 23 Nov — Hooks pack (test-on-save, spec-drift executable, changelog) +
  MCP wiring (GitHub MCP, Context7/docs); first full spec→crew run.
- 24 Nov — RepoSentry built from the skeleton by spec only.
- 25 Nov — QuizCrew built from the skeleton by spec only.
- 4 Dec — Hotfix (Kiki's frame-by-frame audit of the demo video):
  (1) CLI tamper test no longer depends on the caller's colour env —
  it sanitises CREWKIT_FORCE_COLOR for the child and strips ANSI
  before asserting, so the suite is 11/11 OK piped, on a TTY, and
  under the demo capture. (2) QuizCrew structure builder AND checker
  now exclude fenced code blocks — `#` comments inside ``` fences in
  README.md were being counted as headings (14 counted, 8 real); the
  checker strips fences by regex, the builder walks lines, and the
  two still agree. (3) Demo renderer wraps long lines instead of
  truncating them (the QUIZ.md Source line was cut mid-word), drops
  blank-only screens, and encodes each screen as an exact-length
  segment — the concat demuxer had silently stretched the closing
  card to ~18s and swallowed a screen. (4) Capture now shows the
  first three multiple-choice questions and the answer key, not just
  the summary card. Video re-rendered: 84s, verified frame-by-frame.

## 2026-12-04 — Voiced cut (101.7s) replaces the silent cut

- Narration generated with the ElevenLabs API (voice: Daniel, model
  eleven_multilingual_v2), 7 segments mapped to the 7 visual beats;
  each screen lasts its narration + 0.5s. Loudness -16 LUFS, AAC 192k.
- `demo/crewkit-demo.mp4` is now the voiced cut (the silent 84s render
  is superseded). Public video: https://youtu.be/96Wtr3lU5JE
