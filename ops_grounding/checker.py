"""Deterministic grounding checker.

Compares a proposed agent answer against the CURRENT version of the correct
entity's source record. It never reads truth_label: stripping or relabelling
a case cannot change its verdict (pinned by tests and evals).

Verdicts: grounded | stale_source | wrong_entity.
Precedence: wrong_entity first -- if the agent used a different entity, the
answer is wrong for the asked entity regardless of the value.
"""
from .data import build_sources, current_record, EVAL_AS_OF

def check_answer(case, sources=None, as_of=EVAL_AS_OF):
    if sources is None: sources=build_sources()
    correct_id=case["entity_id"]; used_id=case["agent_entity_id"]
    current=current_record(sources, correct_id, as_of)["fields"][case["field"]]
    if used_id != correct_id:
        return {"case_id":case["case_id"],"verdict":"wrong_entity","correct":False,
                "expected_value":current,"agent_answer":case["agent_answer"],
                "reason":f"agent used entity {used_id}, question asks about {correct_id}"}
    if case["agent_answer"] == current:
        return {"case_id":case["case_id"],"verdict":"grounded","correct":True,
                "expected_value":current,"agent_answer":case["agent_answer"],
                "reason":"answer matches current version of correct entity"}
    # Same entity, wrong value: stale if it matches a superseded version.
    rec=sources[correct_id]
    for v in rec["versions"]:
        if v["as_of"]<=as_of and v["fields"][case["field"]]==case["agent_answer"] and v is not current_record(sources,correct_id,as_of):
            return {"case_id":case["case_id"],"verdict":"stale_source","correct":False,
                    "expected_value":current,"agent_answer":case["agent_answer"],
                    "reason":f"answer matches superseded version {v['version']} (as_of {v['as_of']}), not current"}
    return {"case_id":case["case_id"],"verdict":"stale_source","correct":False,
            "expected_value":current,"agent_answer":case["agent_answer"],
            "reason":"answer does not match current version of correct entity"}

def check_corpus(cases, sources=None, as_of=EVAL_AS_OF):
    if sources is None: sources=build_sources()
    return [check_answer(c, sources, as_of) for c in cases]
