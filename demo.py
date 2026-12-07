#!/usr/bin/env python3
"""End-to-end demo: the headline resolution rate hides the defects.

Asserts the full story on the seeded corpus and exits 0 on success.
"""
from ops_grounding.data import build_corpus, build_sources
from ops_grounding.checker import check_corpus
from ops_grounding.metrics import compute_metrics

def main():
    cases=build_corpus(); verdicts=check_corpus(cases, build_sources()); m=compute_metrics(cases,verdicts)
    print("Ops answer grounding -- demo")
    print(f"Cases: {m['total_cases']}  (grounded control + stale-source + wrong-entity)")
    print(f"Agent headline resolution rate : {m['headline_resolution_rate_pct']}%  ({m['resolved_cases']}/{m['total_cases']} resolved)")
    print(f"Checker resolved accuracy      : {m['resolved_answer_accuracy_pct']}%  ({m['correct_resolved']}/{m['resolved_cases']} resolved answers correct)")
    print(f"Correct handling rate          : {m['correct_handling_rate_pct']}%")
    print(f"GAP                            : {m['gap_points']} points hidden inside the headline")
    print(f"Escalation recall for defects  : {m['escalation_recall_for_defects_pct']}%  ({m['defective_escalated']}/{m['defective_cases']} defective answers escalated)")
    for k,v in m["per_class"].items():
        print(f"  {k:13s} cases={v['cases']:2d} resolved_accuracy={v['resolved_accuracy_pct']}%")
    assert m["headline_resolution_rate_pct"]==90.0
    assert m["correct_handling_rate_pct"]==50.0
    assert m["gap_points"]==40.0
    assert all(v["verdict"]==c["truth_label"] for c,v in zip(cases,verdicts))
    print("DEMO PASS: every planted stale-source and wrong-entity answer was caught; no grounded answer was flagged.")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
