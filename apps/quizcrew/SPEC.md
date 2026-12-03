# Spec draft — QuizCrew (proof app B)

One-page spec, draft written 20 Nov 2026. This is the only input the
QuizCrew crew gets: it is built from the CrewKit skeleton by this spec alone
on 25 Nov per the build plan. Its job is to prove the same skeleton that
triages GitHub repos can run a completely different, non-developer job
without skeleton edits.

## Problem

Students cram from long syllabus PDFs by re-reading them, which barely
works. Turning a 60-page PDF into good practice questions and digestible
summaries takes hours nobody has during exam week — so it never happens,
and the PDF wins.

## Users

Students (and self-learners) with a syllabus, textbook chapter, or lecture
PDF and an exam date.

## The crew (assembled by CrewKit from this spec)

- **Planner** — reads the PDF's structure and breaks it into study units
  (chapters/topics), then schedules them across the days until the exam:
  one unit per day, hardest units earliest.
- **Builder** — for each unit, produces the day's study set: a short summary
  card (the unit in plain language, key terms defined) and a quiz —
  multiple-choice and short-answer questions drawn only from that unit.
- **Checker** — verifies every question against the source PDF: the correct
  answer must actually be supported by the text, distractors must be wrong
  for a findable reason, and no question may use material outside the PDF.
  Unsupported questions are cut, not shipped.

## Inputs

- One syllabus/textbook PDF (uploaded by the user; processed locally).
- An exam date (sets the daily schedule).

## Outputs

- A daily study set in the shared CrewKit dashboard: today's summary card
  plus today's quiz, with answers revealed after the attempt.
- A progress view: units covered, quiz scores per unit, weak units flagged
  for a repeat round.

## Rules

- Questions come only from the PDF — no outside knowledge, no invented
  facts. If the PDF is thin on a topic, the card says so.
- Plain language in cards; technical terms from the PDF are kept but
  defined in one line.
- One unit per day by default; the user can pull the next unit early.

## Out of scope (v1)

- No multi-PDF courses, no accounts/sharing, no handwriting/OCR of scanned
  notes (clean text PDFs only).

## Sprint amendment (2026-12-03, written before the build per steering)

The Kiroween sprint build runs this crew in **local Markdown mode**: the
input is one Markdown study document instead of a PDF (PDF text
extraction is the skeleton capability the day-1 Kiro review flagged as
missing — finding 4 — and Markdown is the local document feed that
exists today), and the output is a single study set written to
`QUIZ.md` instead of a multi-day dashboard schedule. The crew contract
is unchanged — planner / builder / checker, one acceptance check per
task, nothing ships without a checker pass — and the spec's core rule
is enforced mechanically: **every question and answer must be grounded
in the source document, verified by the checker re-deriving the
extraction independently.** The exam-date scheduling and the progress
view stay spec'd for the next round; the study set below is one day's
set, complete in itself.

The five tasks and their measurable outputs:

1. **structure** — the document's heading outline: every heading, its
   level, and the word count of its section.
2. **terms** — key terms with one-line definitions, extracted only
   where the document itself defines them (a bold term plus the text
   that defines it on the same line). Every term and definition must
   appear verbatim in the source.
3. **facts** — factual statements carrying a concrete value (a number,
   a version, a date, a count), quoted verbatim from the source with
   their line numbers.
4. **quiz** — one multiple-choice question per extracted term (max 8;
   the correct option is the term's own definition, distractors are
   other terms' definitions) and one fill-in-the-blank question per
   extracted fact (max 8; the blanked value is the answer). No
   duplicate questions; every correct answer grounded in the source.
5. **assemble** — `QUIZ.md` with three sections: a summary card (the
   document's units and its key terms, each defined in one line), the
   questions, and an answer key at the end (answers revealed after the
   attempt, per the spec's Outputs).
