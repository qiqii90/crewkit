# QuizCrew

**A study crew that turns any syllabus PDF into a daily quiz and summary
cards — proof app B, built from the CrewKit skeleton by spec alone.**

Drop in a syllabus PDF and an exam date, and QuizCrew plans the study
schedule, writes one summary card and one source-checked quiz per day, and
tracks which units are weak. Every question is verified against the PDF by
the crew's checker before it reaches the student. It exists to prove the
CrewKit skeleton's versatility: the same foundation that runs a GitHub
triage crew runs a student study crew, unchanged — only the spec differs.

Status: **spec only — NOT built in the Kiroween sprint.** The one-page
spec (`SPEC.md`) is complete and passes the skeleton's spec contract
(problem / inputs / outputs / rules), but no QuizCrew code was written:
the 3 Dec sprint prioritised a CrewKit core that genuinely runs plus
one proof app (RepoSentry) working end-to-end over a second app that
doesn't. QuizCrew remains the skeleton's versatility test for the next
build round — it needs a local document feed (PDF text extraction)
added to the skeleton first, exactly as the day-1 Kiro review predicted
(see `BUILD-LOG.md`, finding 4).
