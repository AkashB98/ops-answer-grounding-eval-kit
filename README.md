# ops-answer-grounding-eval-kit

**A partner-ops agent can report 90% resolution while half its resolved answers are wrong.** This kit proves that gap deterministically — with no model, no judge, and no network — by checking agent answers for partner onboarding and deal-status questions against the *current* version of the *correct* partner/deal record.

The two failure modes that hide inside a healthy-looking success readout are exactly the two this kit plants and catches:

1. **Stale-source** — the answer was correct for an old version of the source record, and is wrong now (the partner was `pending_docs` in January; it is `active` today).
2. **Wrong-entity** — the answer comes from a lookalike record (answers about *Northwind Logistics Group* given for *Northwind Logistics*).

Clean grounded answers are the control. Unsupported-claim detection and refusal behaviour are deliberately **not** headline classes here — the scope is these two grounding defects, done exactly.

> Stdlib-only Python. Deterministic (seed `20261207`). Synthetic data only. No secrets, no API keys, no personal data.

## What it proves about the author

- **Applied-AI evaluation for operations agents:** success metrics (resolution rate) are not output quality — this kit builds the checker that separates them, the core of evaluating agents deployed for partner onboarding / deal-status work.
- **Grounding discipline:** versioned sources with as-of dates, entity identity as a first-class check, and a label-blind deterministic verifier — no LLM judge anywhere.
- **Honest measurement:** per-class accuracy and escalation correctness are reported next to the headline, including where the numbers are unflattering.

## Quick start

```bash
python3 demo.py                          # end-to-end demo, exits 0
python3 cli.py report                    # metrics readout vs checker truth (JSON)
python3 cli.py check                     # PASS/FAIL: checker vs planted labels
python3 cli.py cases                     # every case with its verdict
python3 -m unittest discover -s tests -v # 18 tests
python3 run_evals.py                     # 17 golden evals -> eval_report.json
```

No install step. Python 3.10+.

## How it works

**Sources** (`ops_grounding/data.py`) — 12 synthetic partners in 6 lookalike pairs, each with two versions: v1 as of 2026-01-15 (superseded) and v2 as of 2026-06-15 (current at the evaluation as-of date, 2026-12-01). Fields: `onboarding_status`, `deal_status`, `sla_tier`. Values are constructed so every field changes between versions and differs between lookalikes — a planted wrong answer can never accidentally be right.

**Corpus** — 60 planted cases: 30 grounded, 15 stale-source, 15 wrong-entity, interleaved under a fixed seed. Each case carries the agent's proposed answer, the entity and source version the agent used, and whether the agent resolved or escalated it.

**Checker** (`ops_grounding/checker.py`) — compares the proposed answer against the current version of the correct entity: wrong entity → `wrong_entity`; right entity but a value matching only a superseded version → `stale_source`; matches current → `grounded`. The checker never reads the planted truth label — stripping or relabelling a case cannot change its verdict (pinned by tests and evals).

**Metrics** (`ops_grounding/metrics.py`) — the agent's headline (resolution rate) set against checker truth: resolved-answer accuracy, correct-handling rate (resolved-and-correct, or escalated-and-defective), escalation recall for defects, and per-class resolved accuracy.

## Headline results (seeded corpus, verified by demo + evals)

| Metric | Value |
|---|---|
| Agent headline resolution rate | **90.0%** (54/60 resolved) |
| Checker resolved-answer accuracy | **50.0%** (27/54 resolved answers correct) |
| Correct handling rate | **50.0%** (30/60) |
| **Gap hidden inside the headline** | **40.0 points** |
| Escalation recall for defects | **10.0%** (only 3/30 defective answers escalated) |
| Per-class resolved accuracy — grounded | 100.0% (27/27) |
| Per-class resolved accuracy — stale-source | 0.0% (0/14 resolved) |
| Per-class resolved accuracy — wrong-entity | 0.0% (0/13 resolved) |

The readout a team would dashboard — 90% resolved — looks healthy. The checker shows half the resolved answers were stale or about the wrong partner, and the agent escalated almost none of them. That is the point of the kit: instrument the quality layer *before* the success metric is trusted.

Golden evals: **17/17 passed**; `eval_report.json` is byte-stable across runs (md5 `22dfef081277fcdf2a2d40aaa6a8d7b9`). Tests: **18/18 passed**.

## POC framing

As a 2–3 week proof of concept for a partner-ops or marketing-ops team running an agent over CRM / partner records: plug the checker in front of the team's real (versioned) source export, keep the two defect classes and the metrics-vs-quality readout, and replace the synthetic corpus with a sampled, human-labelled set of the agent's real answers. Success criterion agreed up front: the gap between headline resolution and checker accuracy is measured and reported per class — not a promise that the agent is fixed.

## Differentiation vs audit-verifier-kit

`audit-verifier-kit` (sibling repo) verifies *audit findings against their cited evidence* — fabricated citations, wrong quotes, wrong conclusions, stale evidence windows. This kit is different in object and in question: it checks *live ops answers against the current version of the correct entity record*, and its headline is not a confusion matrix but the **gap between the agent's own success metric and checker-measured quality**, including escalation correctness. Different data model (versioned entity records + lookalike pairs), different failure classes, different readout.

## Honest limits

- **Synthetic, planted corpus.** Perfect per-class separation is the expected bar on planted defects, not evidence about any real agent. Real value comes from running the checker on sampled real answers.
- **Exact-match checking only.** An answer must equal the current field value; paraphrase, units, and free-text answers are out of scope.
- **Two defect classes only, by design.** Unsupported claims, refusals, reasoning errors, and multi-hop mistakes are not measured here.
- **Escalation model is simple.** A defective answer that was escalated counts as correctly handled; the cost of over-escalating good answers is shown in the counts (3 grounded escalations) but not priced.
- **Version selection is "latest as-of ≤ evaluation date".** No bitemporal / transaction-time handling, no tombstones or record merges — real CRM exports are messier.

## Layout

```
ops_grounding/   data.py (sources + corpus) · checker.py · metrics.py · cli.py
cli.py           root CLI wrapper
demo.py          asserted end-to-end demo (exit 0)
run_evals.py     golden evals -> eval_report.json (also under evals/)
tests/           18 unittest tests
```

## License

MIT — see `LICENSE`.
