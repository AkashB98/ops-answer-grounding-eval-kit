#!/usr/bin/env python3
"""Wrapper: runs the root golden evals (single source of truth)."""
import pathlib, runpy, sys
root=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root))
if __name__=="__main__": raise SystemExit(runpy.run_path(str(root/"run_evals.py"), run_name="__main__"))
