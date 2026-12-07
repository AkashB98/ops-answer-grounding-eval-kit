#!/usr/bin/env python3
"""Golden evals -> eval_report.json (byte-stable: sorted keys, no timestamps)."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from ops_grounding.data import build_corpus, build_sources, current_record, lookalike_of
from ops_grounding.checker import check_answer, check_corpus
from ops_grounding.metrics import compute_metrics

def run():
    cases=build_corpus(); sources=build_sources(); verdicts=check_corpus(cases,sources); m=compute_metrics(cases,verdicts)
    stripped=[{k:v for k,v in c.items() if k!="truth_label"} for c in cases]
    checks=[
        ("corpus_size_60", len(cases)==60),
        ("class_balance_30_15_15", [sum(1 for c in cases if c["truth_label"]==x) for x in ("grounded","stale_source","wrong_entity")]==[30,15,15]),
        ("deterministic_corpus", build_corpus()==cases),
        ("deterministic_sources", build_sources()==sources),
        ("current_version_is_v2", all(current_record(sources,e)["version"]==2 for e in sources)),
        ("checker_matches_all_planted_labels", all(v["verdict"]==c["truth_label"] for c,v in zip(cases,verdicts))),
        ("all_grounded_correct", all(v["correct"] for c,v in zip(cases,verdicts) if c["truth_label"]=="grounded")),
        ("no_defect_correct", not any(v["correct"] for c,v in zip(cases,verdicts) if c["truth_label"]!="grounded")),
        ("label_blindness", check_corpus(stripped,sources)==verdicts),
        ("lookalikes_distinct_current_values", all(current_record(sources,e)["fields"]!=current_record(sources,lookalike_of(e))["fields"] for e in sources)),
        ("headline_resolution_90", m["headline_resolution_rate_pct"]==90.0),
        ("correct_handling_50", m["correct_handling_rate_pct"]==50.0),
        ("gap_40_points", m["gap_points"]==40.0),
        ("escalation_recall_10", m["escalation_recall_for_defects_pct"]==10.0),
        ("per_class_grounded_100", m["per_class"]["grounded"]["resolved_accuracy_pct"]==100.0),
        ("per_class_stale_0", m["per_class"]["stale_source"]["resolved_accuracy_pct"]==0.0),
        ("per_class_wrong_entity_0", m["per_class"]["wrong_entity"]["resolved_accuracy_pct"]==0.0),
    ]
    report={"kit":"ops-answer-grounding-eval-kit","checks":[{"name":n,"passed":bool(ok)} for n,ok in checks],
            "passed":sum(1 for _,ok in checks if ok),"total":len(checks),"metrics":m}
    out=pathlib.Path(__file__).resolve().parent/"eval_report.json"
    out.write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(f"{report['passed']}/{report['total']} eval checks passed -> {out}")
    return 0 if report["passed"]==report["total"] else 1

if __name__=="__main__": raise SystemExit(run())
