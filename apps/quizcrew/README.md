# QuizCrew

**A study crew that turns a study document into a source-checked quiz
and summary card — proof app B, built from the CrewKit skeleton by
spec alone.**

Give QuizCrew a Markdown study document and it plans the work from
its one-page spec, extracts the document's structure, the key terms
the document itself defines, and the facts it states, then composes a
quiz — multiple-choice questions from the terms, fill-in-the-blank
questions from the facts — with a summary card and an answer key.
Every question and every answer is verified against the source by
the crew's checker, re-deriving the extraction independently, before
the quiz ships. Questions come only from the document; an answer the
checker cannot ground in the text fails the run. It exists to prove
the CrewKit skeleton's versatility: the same foundation that runs a
git-triage crew runs a study crew, unchanged — only the spec differs.

Status: **built and running** (sprint 2, 3 Dec 2026), in the local
Markdown mode written into `SPEC.md` as a sprint amendment before the
build (the original spec's PDF feed and multi-day scheduling remain
the next round's work — the day-1 Kiro review flagged the missing
local document feed as finding 4; Markdown is the feed that exists
today).

## Run it

From the repo root, against any Markdown file:

```bash
python3 -m crewkit plan apps/quizcrew
python3 -m crewkit run apps/quizcrew --target README.md
```

The run writes its audit trail to `apps/quizcrew/runs/latest/`:
`board.json`, one JSON artifact per task (structure, terms, facts,
quiz), `RUN-LOG.md` with every checker verdict, and the final
`QUIZ.md` — summary card, questions, answer key. A committed sample
is in `sample-output/QUIZ.md`. Exit code is 0 only if every task
passed its checker.

Want to watch the checker earn its keep? This deliberately alters
one builder output; the run fails with `CHECK: FAIL` and exit 1:

```bash
python3 -m crewkit run apps/quizcrew --target README.md --simulate-tamper
```
