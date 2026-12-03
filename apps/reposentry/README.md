# RepoSentry

**A GitHub triage crew for solo maintainers — proof app A, built from the
CrewKit skeleton by spec alone.**

RepoSentry watches a GitHub repo's incoming issues and PRs and does the
triage a maintainer has no time for: it classifies each item, finds likely
duplicates, and drafts the "can you add reproduction steps?" replies —
every action verified by the crew's checker and approved by the maintainer
before anything is posted. It exists to prove the CrewKit skeleton works for
a real developer-tool job: spec in (`SPEC.md` in this folder), working crew
out.

Status: **built and running (local mode), 3 Dec 2026.** The crew in
`reposentry.py` runs end-to-end against a local git repository — see the
sprint amendment at the bottom of `SPEC.md` for how local mode maps to
the GitHub-triage spec. Run it from the repo root:

```bash
python3 -m crewkit run apps/reposentry --target /path/to/any/git/repo
```

The run writes its audit trail to `apps/reposentry/runs/latest/`
(`board.json`, one JSON artifact per task, `RUN-LOG.md`) and the final
product, `REPORT.md`: inventory, change hotspots, debt markers, commit
activity, and triage notes. Every number in the report was verified by
the checker re-deriving it through a different git command — the
verdicts are in `RUN-LOG.md`.
