"""QuizCrew crew — local Markdown mode.

Built from the CrewKit skeleton by ``SPEC.md`` in this folder (see the
sprint amendment at the bottom of that spec: the sprint build runs the
crew against a *local Markdown study document* instead of a PDF, and
produces one study set as ``QUIZ.md``). The crew reads the document's
structure, extracts the key terms the document itself defines and the
facts it states, and composes a quiz from them — every question and
every answer verified by the checker re-deriving the extraction
independently before the quiz is allowed to ship. Questions come only
from the source document; that is the spec's core rule, enforced here
mechanically.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

FINAL_PRODUCT = "QUIZ.md"

MAX_MC_QUESTIONS = 8   # per the spec amendment: one per term, max 8
MAX_SA_QUESTIONS = 8   # per the spec amendment: one per fact, max 8

# Bold spans that are labels, not terms (a document's status line etc.).
_SKIP_TERMS = {"working"}

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
_BOLD_RE = re.compile(r"\*\*(.+?)\*\*")
_NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)*")
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")


def _read_source(ctx) -> str:
    return Path(ctx["target"]).read_text(encoding="utf-8")


def _eligible_lines(text: str):
    """Yield (lineno, line) outside fenced code blocks, headings excluded
    only when the caller asks. Fences are tracked by toggling on ``` lines.
    """
    in_fence = False
    for lineno, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        yield lineno, line


# --------------------------------------------------------------- structure

def build_structure(ctx):
    text = _read_source(ctx)
    # Only lines outside fenced code blocks can be headings or body
    # text: a `#` comment inside a ``` fence is code, not a heading.
    eligible = list(_eligible_lines(text))
    headings = []  # (index into eligible, lineno, level, title)
    for idx, (lineno, line) in enumerate(eligible):
        m = _HEADING_RE.match(line)
        if m:
            headings.append((idx, lineno, len(m.group(1)), m.group(2)))
    sections = []
    for i, (idx, lineno, level, title) in enumerate(headings):
        end_idx = headings[i + 1][0] if i + 1 < len(headings) else len(eligible)
        body = "\n".join(line for _, line in eligible[idx + 1:end_idx])
        sections.append(
            {
                "title": title,
                "level": level,
                "line": lineno,
                "words": len(body.split()),
            }
        )
    return {"sections": sections, "heading_count": len(sections)}


# Fenced code blocks, removed wholesale by the structure checker: the
# opening fence line through its closing fence line (or end of text
# when a fence is never closed).
_FENCE_BLOCK_RE = re.compile(
    r"^[ \t]*```[^\n]*\n(?:.*\n)*?(?:^[ \t]*```[^\n]*(?:\n|\Z)|\Z)",
    flags=re.MULTILINE,
)


def check_structure(ctx, product):
    # Independent re-derivation: fenced code blocks are stripped from
    # the raw text with one regex (the builder instead walks the lines
    # toggling a fence flag), then headings are recounted with a regex
    # pass and word counts come from the character spans between
    # heading matches in the stripped text.
    text = _FENCE_BLOCK_RE.sub("", _read_source(ctx))
    matches = list(re.finditer(r"^(#{1,6})\s+(.*?)\s*$", text, flags=re.MULTILINE))
    if len(matches) != product["heading_count"]:
        return False, (
            f"heading count mismatch: builder {product['heading_count']}, "
            f"regex recount {len(matches)}"
        )
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[m.end():end]
        words = len(body.split())
        mine = product["sections"][i]
        if mine["title"] != m.group(2) or mine["level"] != len(m.group(1)):
            return False, f"heading {i + 1} mismatch: builder {mine['title']!r}, recount {m.group(2)!r}"
        if mine["words"] != words:
            return False, (
                f"word count mismatch in section {mine['title']!r}: "
                f"builder {mine['words']}, recount {words}"
            )
    return True, (
        f"all {product['heading_count']} headings and section word counts "
        "confirmed by an independent regex pass (fences excluded)"
    )


# ------------------------------------------------------------------- terms

def _clean_definition(raw: str) -> str:
    """The text after a bold term, trimmed to its defining clause."""
    s = raw.strip()
    while s and s[0] in " \t—–-:(`":
        s = s[1:].lstrip()
    lowered = s.lower()
    for lead in ("that ", "is "):
        if lowered.startswith(lead):
            s = s[len(lead):]
            break
    cut = len(s)
    for sep in (", ", ". ", "; ", " — "):
        idx = s.find(sep)
        if idx != -1:
            cut = min(cut, idx)
    s = s[:cut].rstrip()
    # Trim dangling tails ("... maintainers) and") until stable.
    changed = True
    while changed:
        changed = False
        if s.endswith("."):
            s = s[:-1].rstrip()
            changed = True
        for tail in (" and", " or"):
            if s.lower().endswith(tail):
                s = s[: -len(tail)].rstrip()
                changed = True
        while s.endswith(")") and s.count(")") > s.count("("):
            s = s[:-1].rstrip()
            changed = True
    return s


def _term_eligible(term: str, definition: str) -> bool:
    if not term or len(term.split()) > 5:
        return False
    if term.strip().lower() in _SKIP_TERMS:
        return False
    return len(definition.split()) >= 3


def build_terms(ctx):
    text = _read_source(ctx)
    terms = []
    seen = set()
    for lineno, line in _eligible_lines(text):
        if line.lstrip().startswith("#"):
            continue
        for m in _BOLD_RE.finditer(line):
            term = m.group(1).strip()
            rest = line[m.end():]
            next_bold = rest.find("**")
            if next_bold != -1:
                rest = rest[:next_bold]
            definition = _clean_definition(rest)
            key = term.lower()
            if key in seen or not _term_eligible(term, definition):
                continue
            seen.add(key)
            terms.append(
                {"term": term, "definition": definition, "line": lineno}
            )
    return {"terms": terms, "term_count": len(terms)}


def _extract_terms_independent(text: str):
    """Second implementation of the same documented extraction rules:
    manual index scanning instead of regex finditer, fence removal by
    regex instead of a state machine."""
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    terms, seen = [], set()
    for lineno, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("#"):
            continue
        pos = 0
        while True:
            start = line.find("**", pos)
            if start == -1:
                break
            end = line.find("**", start + 2)
            if end == -1:
                break
            term = line[start + 2:end].strip()
            rest = line[end + 2:]
            nxt = rest.find("**")
            if nxt != -1:
                rest = rest[:nxt]
            definition = _clean_definition(rest)
            pos = end + 2
            key = term.lower()
            if key in seen or not _term_eligible(term, definition):
                continue
            seen.add(key)
            terms.append({"term": term, "definition": definition, "line": None})
    return terms


def check_terms(ctx, product):
    text = _read_source(ctx)
    lines = text.splitlines()
    # Grounding: every term is a bold span in the source and its
    # definition appears verbatim on that same source line, after it.
    for t in product["terms"]:
        line = lines[t["line"] - 1] if 1 <= t["line"] <= len(lines) else ""
        span = f"**{t['term']}**"
        if span not in line:
            return False, f"term {t['term']!r} is not a bold span on its claimed line {t['line']}"
        after = line.split(span, 1)[1]
        if t["definition"] not in after:
            return False, (
                f"definition of {t['term']!r} is not grounded in the source: "
                f"{t['definition']!r} does not appear after the term on line {t['line']}"
            )
    # Independent recount with the second implementation. Line numbers
    # are the builder's bookkeeping (verified above); the extraction
    # itself — terms, definitions, order — must match exactly.
    recount = _extract_terms_independent(text)
    mine = [
        {"term": t["term"], "definition": t["definition"], "line": None}
        for t in product["terms"]
    ]
    if recount != mine:
        return False, (
            f"term extraction mismatch: builder found {len(mine)}, "
            f"independent recount found {len(recount)}"
        )
    return True, (
        f"all {product['term_count']} terms and definitions confirmed "
        "grounded in the source by an independent re-extraction"
    )


# ------------------------------------------------------------------- facts

def _sentences(line: str) -> list[str]:
    parts = _SENTENCE_SPLIT_RE.split(line.strip())
    return [p.strip() for p in parts if p.strip()]


def build_facts(ctx):
    text = _read_source(ctx)
    facts = []
    seen = set()
    for lineno, line in _eligible_lines(text):
        if line.lstrip().startswith("#"):
            continue
        for sentence in _sentences(line):
            m = _NUMBER_RE.search(sentence)
            if not m or len(sentence.split()) < 4 or len(sentence) > 300:
                continue
            if sentence in seen:
                continue
            seen.add(sentence)
            facts.append(
                {"sentence": sentence, "value": m.group(0), "line": lineno}
            )
    return {"facts": facts, "fact_count": len(facts)}


def check_facts(ctx, product):
    text = _read_source(ctx)
    # Grounding: every quoted fact is a verbatim substring of the source
    # and its value really is the first number in it.
    for f in product["facts"]:
        if f["sentence"] not in text:
            return False, f"fact is not a verbatim quote of the source: {f['sentence']!r}"
        m = _NUMBER_RE.search(f["sentence"])
        if not m or m.group(0) != f["value"]:
            return False, f"fact value mismatch: builder claimed {f['value']!r}"
    # Independent recount: strip fences with a regex, resplit, recount.
    stripped = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    count = 0
    seen = set()
    for line in stripped.splitlines():
        if line.lstrip().startswith("#"):
            continue
        for sentence in _sentences(line):
            if (
                _NUMBER_RE.search(sentence)
                and len(sentence.split()) >= 4
                and len(sentence) <= 300
                and sentence not in seen
            ):
                seen.add(sentence)
                count += 1
    if count != product["fact_count"]:
        return False, (
            f"fact count mismatch: builder {product['fact_count']}, recount {count}"
        )
    return True, (
        f"all {product['fact_count']} facts confirmed as verbatim source "
        "quotes by an independent recount"
    )


# -------------------------------------------------------------------- quiz

def _compose_quiz(terms: list[dict], facts: list[dict]) -> list[dict]:
    """The documented composition rules (spec amendment, task 4)."""
    questions = []
    n = len(terms)
    for i, t in enumerate(terms[:MAX_MC_QUESTIONS]):
        options = [t["definition"]]
        for step in (1, 2, 3):
            if n > 1:
                other = terms[(i + step) % n]["definition"]
                if other not in options:
                    options.append(other)
        answer_index = i % len(options)
        ordered = options[:]
        ordered.insert(answer_index, ordered.pop(0))
        questions.append(
            {
                "id": f"q{len(questions) + 1}",
                "type": "multiple-choice",
                "question": (
                    f"Which of the following is the document's definition "
                    f"of \"{t['term']}\"?"
                ),
                "options": ordered,
                "answer_index": answer_index,
                "answer": t["definition"],
                "source": f"line {t['line']}",
            }
        )
    for f in facts[:MAX_SA_QUESTIONS]:
        blanked = f["sentence"].replace(f["value"], "_____", 1)
        questions.append(
            {
                "id": f"q{len(questions) + 1}",
                "type": "fill-in-the-blank",
                "question": f"According to the document: {blanked}",
                "options": [],
                "answer_index": None,
                "answer": f["value"],
                "source": f"line {f['line']}",
            }
        )
    return questions


def _load(run_dir: Path, name: str) -> dict:
    return json.loads((run_dir / f"{name}.json").read_text(encoding="utf-8"))


def build_quiz(ctx):
    run_dir = ctx["run_dir"]
    terms = _load(run_dir, "terms")["terms"]
    facts = _load(run_dir, "facts")["facts"]
    questions = _compose_quiz(terms, facts)
    return {
        "questions": questions,
        "question_count": len(questions),
        "mc_count": sum(1 for q in questions if q["type"] == "multiple-choice"),
        "sa_count": sum(1 for q in questions if q["type"] == "fill-in-the-blank"),
    }


def check_quiz(ctx, product):
    run_dir = ctx["run_dir"]
    text = _read_source(ctx)
    terms = _load(run_dir, "terms")["terms"]
    facts = _load(run_dir, "facts")["facts"]
    expected = _compose_quiz(terms, facts)
    if product["questions"] != expected:
        return False, "quiz does not match the documented composition rules applied to the checked terms/facts"
    texts = [q["question"] for q in product["questions"]]
    if len(set(texts)) != len(texts):
        return False, "duplicate questions found"
    if product["mc_count"] != min(MAX_MC_QUESTIONS, len(terms)):
        return False, "multiple-choice count does not match the spec rule (one per term, max 8)"
    if product["sa_count"] != min(MAX_SA_QUESTIONS, len(facts)):
        return False, "fill-in count does not match the spec rule (one per fact, max 8)"
    for q in product["questions"]:
        if q["answer"] not in text:
            return False, f"answer to {q['id']} is not grounded in the source: {q['answer']!r}"
        if q["type"] == "multiple-choice":
            if q["options"][q["answer_index"]] != q["answer"]:
                return False, f"{q['id']}: the marked-correct option is not the answer"
            if len(set(q["options"])) != len(q["options"]):
                return False, f"{q['id']}: duplicate options"
    return True, (
        f"all {product['question_count']} questions re-derived from the "
        "checked terms/facts; every answer grounded, no duplicates"
    )


# ---------------------------------------------------------------- assemble

def build_assemble(ctx):
    run_dir = ctx["run_dir"]
    structure = _load(run_dir, "structure")
    terms = _load(run_dir, "terms")["terms"]
    quiz = _load(run_dir, "quiz")
    target = Path(ctx["target"])

    lines = [
        f"# Quiz — {target.name}",
        "",
        f"Source: `{target.name}` · Generated by QuizCrew (CrewKit). "
        "Every answer was verified against the source document by the "
        "crew's checker before this quiz shipped.",
        "",
        "## Summary card",
        "",
        "Units in this document:",
        "",
    ]
    for s in structure["sections"]:
        if s["level"] <= 2:
            lines.append(f"- {s['title']} ({s['words']} words)")
    lines += ["", "Key terms, as the document defines them:", ""]
    for t in terms:
        lines.append(f"- **{t['term']}** — {t['definition']}")
    lines += ["", "## Questions", "", "### Multiple choice", ""]
    number = 0
    for q in quiz["questions"]:
        if q["type"] != "multiple-choice":
            continue
        number += 1
        lines.append(f"{number}. {q['question']}")
        for j, opt in enumerate(q["options"]):
            lines.append(f"   {'ABCDEFGH'[j]}. {opt}")
        lines.append("")
    lines += ["### Fill in the blank", ""]
    for q in quiz["questions"]:
        if q["type"] != "fill-in-the-blank":
            continue
        number += 1
        lines.append(f"{number}. {q['question']}")
        lines.append("")
    lines += ["## Answer key", ""]
    number = 0
    for q in quiz["questions"]:
        number += 1
        if q["type"] == "multiple-choice":
            letter = "ABCDEFGH"[q["answer_index"]]
            lines.append(f"{number}. {letter} — {q['answer']} ({q['source']})")
        else:
            lines.append(f"{number}. {q['answer']} ({q['source']})")
    lines.append("")
    (run_dir / FINAL_PRODUCT).write_text("\n".join(lines), encoding="utf-8")
    return {
        "quiz_file": FINAL_PRODUCT,
        "question_count": quiz["question_count"],
        "term_count": len(terms),
        "section_count": structure["heading_count"],
    }


def check_assemble(ctx, product):
    run_dir = ctx["run_dir"]
    path = run_dir / FINAL_PRODUCT
    if not path.exists():
        return False, "QUIZ.md was not written"
    text = path.read_text(encoding="utf-8")
    for section in ("## Summary card", "## Questions", "## Answer key"):
        if section not in text:
            return False, f"QUIZ.md is missing section {section!r}"
    quiz = _load(run_dir, "quiz")
    if product["question_count"] != quiz["question_count"]:
        return False, "assemble product disagrees with the checked quiz artifact"
    numbered = re.findall(r"^\d+\. ", text, flags=re.MULTILINE)
    # Questions are numbered in two blocks (questions + answer key),
    # so the file must carry exactly twice the question count.
    if len(numbered) != 2 * quiz["question_count"]:
        return False, (
            f"numbered entries mismatch: found {len(numbered)}, expected "
            f"{2 * quiz['question_count']} (questions + answer key)"
        )
    terms = _load(run_dir, "terms")["terms"]
    for t in terms:
        if f"**{t['term']}**" not in text:
            return False, f"summary card is missing term {t['term']!r}"
    for q in quiz["questions"]:
        if q["answer"] not in text:
            return False, f"answer key is missing the answer to {q['id']}"
    return True, (
        "QUIZ.md contains the summary card, all "
        f"{quiz['question_count']} questions and the full answer key"
    )


# ------------------------------------------------------------- tamper demo

TAMPER_TASK = "terms"


def tamper_product(product: dict) -> dict:
    """--simulate-tamper: fabricate the first term's definition.

    The fabricated text appears nowhere in the source, so the checker's
    grounding verification must reject the terms task (CHECK: FAIL).
    """
    product = json.loads(json.dumps(product))
    if product["terms"]:
        product["terms"][0]["definition"] = (
            "A fabricated definition that appears nowhere in the source document."
        )
    return product


TASKS = [
    {
        "id": "structure",
        "title": "Extract the document outline",
        "acceptance": "Heading list and section word counts match an independent regex recount.",
        "build": build_structure,
        "check": check_structure,
    },
    {
        "id": "terms",
        "title": "Extract key terms and their definitions",
        "acceptance": "Every term and definition appears verbatim in the source, confirmed by an independent re-extraction.",
        "build": build_terms,
        "check": check_terms,
    },
    {
        "id": "facts",
        "title": "Extract factual statements with concrete values",
        "acceptance": "Every fact is a verbatim source quote and the count matches an independent recount.",
        "build": build_facts,
        "check": check_facts,
    },
    {
        "id": "quiz",
        "title": "Compose the quiz from terms and facts",
        "acceptance": "Question counts match the spec rules, no duplicates, every answer grounded in the source.",
        "build": build_quiz,
        "check": check_quiz,
    },
    {
        "id": "assemble",
        "title": "Assemble QUIZ.md (summary card, questions, answer key)",
        "acceptance": "QUIZ.md contains all three sections, every question, and the full answer key.",
        "build": build_assemble,
        "check": check_assemble,
    },
]
