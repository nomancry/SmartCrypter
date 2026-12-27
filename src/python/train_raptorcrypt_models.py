#!/usr/bin/env python3
"""
train_raptorcrypt_models.py
Wrapper to call existing train_neurocrypt_models pipeline (compat shim in src/python)
"""
import runpy
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.append(str(Path(__file__).parent))
    runpy.run_path(str(Path(__file__).parent / "train_neurocrypt_models.py"), run_name="__main__")
