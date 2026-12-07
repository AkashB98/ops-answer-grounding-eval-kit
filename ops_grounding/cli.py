"""CLI implementation (also exposed via root cli.py)."""
import argparse, json, sys
from .data import build_corpus, build_sources
from .checker import check_corpus
from .metrics import compute_metrics

def main(argv=None):
    p=argparse.ArgumentParser(prog="ops-grounding", description="Grounding checker for partner/deal ops agent answers (stale-source + wrong-entity).")
    sub=p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("report", help="print metrics readout vs checker truth")
    sub.add_parser("check", help="exit 0 if checker catches all planted defects, else 1")
    sub.add_parser("cases", help="print every case with its checker verdict")
    args=p.parse_args(argv)
    cases=build_corpus(); sources=build_sources(); verdicts=check_corpus(cases,sources)
    if args.cmd=="report":
        print(json.dumps(compute_metrics(cases,verdicts), indent=2, sort_keys=True)); return 0
    if args.cmd=="cases":
        for c,v in zip(cases,verdicts):
            print(f"{c['case_id']} {c['truth_label']:13s} agent={c['agent_action']:9s} verdict={v['verdict']:13s} correct={v['correct']}")
        return 0
    if args.cmd=="check":
        ok=all((v["verdict"]==c["truth_label"]) for c,v in zip(cases,verdicts))
        print("PASS: checker verdict matches planted label on all cases" if ok else "FAIL: mismatch")
        return 0 if ok else 1
    return 2

if __name__=="__main__": sys.exit(main())
