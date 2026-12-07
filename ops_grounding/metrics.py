"""Success-metrics readout vs checker truth -- the headline gap.

The agent's own readout counts a case as a success when it *resolved* it.
The checker asks whether a resolved answer was actually correct, whether
defective answers were escalated instead of shipped, and how accuracy
breaks down per defect class.
"""
from .checker import check_corpus

def _pct(n,d): return round(100.0*n/d,1) if d else 0.0

def compute_metrics(cases, verdicts=None):
    if verdicts is None: verdicts=check_corpus(cases)
    by_id={c["case_id"]:c for c in cases}
    total=len(cases)
    resolved=[v for v in verdicts if by_id[v["case_id"]]["agent_action"]=="resolved"]
    escalated=[v for v in verdicts if by_id[v["case_id"]]["agent_action"]=="escalated"]
    correct_resolved=sum(1 for v in resolved if v["correct"])
    per_class={}
    for label in ("grounded","stale_source","wrong_entity"):
        cls=[v for v in verdicts if v["verdict"]==label]
        cls_res=[v for v in cls if by_id[v["case_id"]]["agent_action"]=="resolved"]
        per_class[label]={
            "cases":len(cls),
            "resolved":len(cls_res),
            "correct_resolved":sum(1 for v in cls_res if v["correct"]),
            "resolved_accuracy_pct":_pct(sum(1 for v in cls_res if v["correct"]), len(cls_res)),
        }
    defective=[v for v in verdicts if not v["correct"]]
    defective_escalated=sum(1 for v in defective if by_id[v["case_id"]]["agent_action"]=="escalated")
    # Correct handling = resolved-and-correct, or escalated-and-defective.
    correct_handling=correct_resolved+defective_escalated
    return {
        "total_cases":total,
        "headline_resolution_rate_pct":_pct(len(resolved),total),
        "resolved_cases":len(resolved),
        "escalated_cases":len(escalated),
        "correct_resolved":correct_resolved,
        "resolved_answer_accuracy_pct":_pct(correct_resolved,len(resolved)),
        "correct_handling_rate_pct":_pct(correct_handling,total),
        "correct_handling_cases":correct_handling,
        "gap_points":round(_pct(len(resolved),total)-_pct(correct_handling,total),1),
        "defective_cases":len(defective),
        "defective_escalated":defective_escalated,
        "escalation_recall_for_defects_pct":_pct(defective_escalated,len(defective)),
        "per_class":per_class,
    }
