import copy, json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ops_grounding.data import build_corpus, build_sources, current_record, lookalike_of, EVAL_AS_OF
from ops_grounding.checker import check_answer, check_corpus
from ops_grounding.metrics import compute_metrics

class TestData(unittest.TestCase):
    def setUp(self): self.cases=build_corpus(); self.sources=build_sources()
    def test_size_and_balance(self):
        self.assertEqual(len(self.cases),60)
        for label,n in (("grounded",30),("stale_source",15),("wrong_entity",15)):
            self.assertEqual(sum(1 for c in self.cases if c["truth_label"]==label),n)
    def test_deterministic(self): self.assertEqual(build_corpus(),self.cases); self.assertEqual(build_sources(),self.sources)
    def test_current_is_latest_at_eval_date(self):
        for e in self.sources: self.assertEqual(current_record(self.sources,e)["version"],2)
    def test_old_differs_from_current(self):
        for rec in self.sources.values():
            for f in rec["versions"][0]["fields"]:
                self.assertNotEqual(rec["versions"][0]["fields"][f], rec["versions"][1]["fields"][f])
    def test_lookalike_values_differ(self):
        for e in self.sources:
            self.assertNotEqual(current_record(self.sources,e)["fields"], current_record(self.sources,lookalike_of(e))["fields"])
    def test_expected_value_is_current(self):
        for c in self.cases:
            self.assertEqual(c["expected_value"], current_record(self.sources,c["entity_id"])["fields"][c["field"]])

class TestChecker(unittest.TestCase):
    def setUp(self): self.cases=build_corpus(); self.sources=build_sources(); self.verdicts=check_corpus(self.cases,self.sources)
    def test_matches_planted_labels(self):
        for c,v in zip(self.cases,self.verdicts): self.assertEqual(v["verdict"],c["truth_label"],c["case_id"])
    def test_grounded_all_correct(self):
        self.assertTrue(all(v["correct"] for c,v in zip(self.cases,self.verdicts) if c["truth_label"]=="grounded"))
    def test_no_defect_correct(self):
        self.assertFalse(any(v["correct"] for c,v in zip(self.cases,self.verdicts) if c["truth_label"]!="grounded"))
    def test_label_blindness(self):
        stripped=[{k:v for k,v in c.items() if k!="truth_label"} for c in self.cases]
        self.assertEqual(check_corpus(stripped,self.sources), self.verdicts)
    def test_relabelled_case_same_verdict(self):
        c=copy.deepcopy(self.cases[0]); v1=check_answer(c,self.sources); c["truth_label"]="wrong_entity"; self.assertEqual(check_answer(c,self.sources),v1)
    def test_wrong_entity_precedence(self):
        for c,v in zip(self.cases,self.verdicts):
            if c["truth_label"]=="wrong_entity": self.assertNotEqual(c["agent_entity_id"],c["entity_id"]); self.assertEqual(v["verdict"],"wrong_entity")
    def test_stale_answer_matches_old_version(self):
        for c in self.cases:
            if c["truth_label"]=="stale_source":
                self.assertEqual(c["agent_answer"], self.sources[c["entity_id"]]["versions"][0]["fields"][c["field"]])
                self.assertEqual(c["agent_source_version"],1)

class TestMetrics(unittest.TestCase):
    def setUp(self): self.m=compute_metrics(build_corpus())
    def test_headline(self): self.assertEqual(self.m["headline_resolution_rate_pct"],90.0); self.assertEqual(self.m["resolved_cases"],54)
    def test_gap(self): self.assertEqual(self.m["correct_handling_rate_pct"],50.0); self.assertEqual(self.m["gap_points"],40.0)
    def test_resolved_accuracy(self): self.assertEqual(self.m["resolved_answer_accuracy_pct"],50.0); self.assertEqual(self.m["correct_resolved"],27)
    def test_escalation_recall(self): self.assertEqual(self.m["escalation_recall_for_defects_pct"],10.0); self.assertEqual(self.m["defective_cases"],30)
    def test_per_class(self):
        self.assertEqual(self.m["per_class"]["grounded"]["resolved_accuracy_pct"],100.0)
        self.assertEqual(self.m["per_class"]["stale_source"]["resolved_accuracy_pct"],0.0)
        self.assertEqual(self.m["per_class"]["wrong_entity"]["resolved_accuracy_pct"],0.0)

if __name__=="__main__": unittest.main()
