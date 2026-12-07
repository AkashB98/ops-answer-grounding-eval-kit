"""Ops answer grounding eval kit: stale-source + wrong-entity checker."""
from .checker import check_answer, check_corpus
from .data import build_corpus, build_sources, EVAL_AS_OF
from .metrics import compute_metrics
__all__ = ["check_answer","check_corpus","build_corpus","build_sources","compute_metrics","EVAL_AS_OF"]
__version__ = "1.0.0"
