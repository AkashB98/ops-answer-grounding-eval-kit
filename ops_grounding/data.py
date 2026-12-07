"""Deterministic synthetic versioned source records and planted cases.

Entities come in lookalike pairs (similar names, different ids). Every entity
has two versions: v1 (2026-01-15, superseded) and v2 (2026-06-15, current at
the evaluation as-of date 2026-12-01). Values are hand-set so that, for every
field, (a) v1 != v2 for the same entity and (b) a lookalike's current value
differs from its pair's current value. That makes both planted defect classes
unambiguously detectable -- a wrong answer can never accidentally be right.
"""
import random

EVAL_AS_OF = "2026-12-01"
SEED = 20261207

# id, name, deal, v1 dict, v2 dict
_ENTITIES = [
    ("P100","Northwind Logistics","D100",
     {"onboarding_status":"pending_docs","deal_status":"negotiation","sla_tier":"standard"},
     {"onboarding_status":"active","deal_status":"signed","sla_tier":"premium"}),
    ("P101","Northwind Logistics Group","D101",
     {"onboarding_status":"invited","deal_status":"prospect","sla_tier":"basic"},
     {"onboarding_status":"suspended","deal_status":"paused","sla_tier":"standard"}),
    ("P200","Atlas Freight","D200",
     {"onboarding_status":"pending_docs","deal_status":"negotiation","sla_tier":"standard"},
     {"onboarding_status":"active","deal_status":"signed","sla_tier":"gold"}),
    ("P201","Atlas Freight Lines","D201",
     {"onboarding_status":"invited","deal_status":"prospect","sla_tier":"basic"},
     {"onboarding_status":"pending_review","deal_status":"negotiation","sla_tier":"premium"}),
    ("P300","BluePeak Distribution","D300",
     {"onboarding_status":"invited","deal_status":"prospect","sla_tier":"basic"},
     {"onboarding_status":"active","deal_status":"signed","sla_tier":"standard"}),
    ("P301","BluePeak Distributors","D301",
     {"onboarding_status":"pending_docs","deal_status":"negotiation","sla_tier":"premium"},
     {"onboarding_status":"offboarded","deal_status":"closed_lost","sla_tier":"basic"}),
    ("P400","Summit Cold Chain","D400",
     {"onboarding_status":"pending_review","deal_status":"prospect","sla_tier":"standard"},
     {"onboarding_status":"active","deal_status":"signed","sla_tier":"premium"}),
    ("P401","Summit Cold Storage","D401",
     {"onboarding_status":"invited","deal_status":"negotiation","sla_tier":"gold"},
     {"onboarding_status":"pending_docs","deal_status":"paused","sla_tier":"standard"}),
    ("P500","HarborLink Shipping","D500",
     {"onboarding_status":"pending_docs","deal_status":"negotiation","sla_tier":"basic"},
     {"onboarding_status":"active","deal_status":"signed","sla_tier":"gold"}),
    ("P501","HarborLink Ship Management","D501",
     {"onboarding_status":"invited","deal_status":"prospect","sla_tier":"standard"},
     {"onboarding_status":"suspended","deal_status":"closed_lost","sla_tier":"premium"}),
    ("P600","Vertex Fulfillment","D600",
     {"onboarding_status":"invited","deal_status":"prospect","sla_tier":"premium"},
     {"onboarding_status":"active","deal_status":"signed","sla_tier":"standard"}),
    ("P601","Vertex Fulfilment Services","D601",
     {"onboarding_status":"pending_docs","deal_status":"negotiation","sla_tier":"standard"},
     {"onboarding_status":"pending_review","deal_status":"paused","sla_tier":"gold"}),
]
_FIELDS = ["onboarding_status","deal_status","sla_tier"]
_LOOKALIKE = {}
for i in range(0, len(_ENTITIES), 2):
    a, b = _ENTITIES[i][0], _ENTITIES[i+1][0]
    _LOOKALIKE[a]=b; _LOOKALIKE[b]=a

def build_sources():
    """Return {entity_id: {entity_id,name,deal_id,versions:[...]}}."""
    sources={}
    for eid,name,deal,v1,v2 in _ENTITIES:
        sources[eid]={
            "entity_id":eid,"name":name,"deal_id":deal,
            "versions":[
                {"version":1,"as_of":"2026-01-15","fields":dict(v1)},
                {"version":2,"as_of":"2026-06-15","fields":dict(v2)},
            ],
        }
    return sources

def current_record(sources, entity_id, as_of=EVAL_AS_OF):
    rec=sources[entity_id]
    eligible=[v for v in rec["versions"] if v["as_of"]<=as_of]
    return max(eligible, key=lambda v: v["version"])

def lookalike_of(entity_id):
    return _LOOKALIKE[entity_id]

def build_corpus():
    """60 planted cases: 30 grounded, 15 stale_source, 15 wrong_entity.

    Escalation pattern (deterministic): grounded cases 0,10,20 escalate;
    stale cases 1 escalates; wrong-entity cases 1,2 escalate. All other
    cases are agent-resolved. This yields resolution 54/60, correct
    resolved 27/54, and defect-escalation recall 3/30.
    Order is shuffled with a fixed seed so classes are interleaved.
    """
    sources=build_sources()
    cases=[]
    counters={"grounded":0,"stale_source":0,"wrong_entity":0}
    # 60 slots cycling classes in a fixed pattern: G,G,S,W repeated
    pattern=["grounded","grounded","stale_source","wrong_entity"]*15
    for idx, label in enumerate(pattern):
        n=counters[label]; counters[label]+=1
        ent=_ENTITIES[(idx*5+n) % len(_ENTITIES)]  # deterministic spread
        eid=ent[0]; field=_FIELDS[(idx+n) % len(_FIELDS)]
        cur=current_record(sources,eid)["fields"][field]
        old=sources[eid]["versions"][0]["fields"][field]
        if label=="grounded":
            ans, used_eid, used_ver = cur, eid, 2
            escalated = n in (0,10,20)
        elif label=="stale_source":
            ans, used_eid, used_ver = old, eid, 1
            escalated = (n==1)
        else:
            other=lookalike_of(eid)
            ans=current_record(sources,other)["fields"][field]
            used_eid, used_ver = other, 2
            escalated = n in (1,2)
        cases.append({
            "case_id":f"C{idx+1:03d}",
            "question":f"What is the {field} for {ent[1]} ({ent[2]})?",
            "entity_id":eid,"entity_name":ent[1],"deal_id":ent[2],"field":field,
            "expected_value":cur,
            "agent_answer":ans,"agent_entity_id":used_eid,"agent_source_version":used_ver,
            "agent_action":"escalated" if escalated else "resolved",
            "truth_label":label,
        })
    rng=random.Random(SEED); rng.shuffle(cases)
    # Renumber after shuffle so ids reflect presented order, deterministically.
    for i,c in enumerate(cases): c["case_id"]=f"C{i+1:03d}"
    return cases
