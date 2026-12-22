"""Small runner shared by the graders: load a student's file, run the checks, report."""
import importlib.util
import sys
import traceback
from pathlib import Path

import torch


def load(folder: Path):
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else folder / "exercise.py"
    if not path.is_file():
        sys.exit(f"file not found: {path}")
    spec = importlib.util.spec_from_file_location("student", path.resolve())
    module = importlib.util.module_from_spec(spec)
    sys.modules["student"] = module                  # needed by dataclasses
    spec.loader.exec_module(module)
    return module


def run(grader_file: str, checks):
    """checks: list of (description, function of the student's module)."""
    torch.set_num_threads(1)
    module = load(Path(grader_file).resolve().parent)
    failed = 0
    for description, check in checks:
        torch.manual_seed(0)
        try:
            check(module)
        except NotImplementedError as error:
            failed += 1
            print(f"FAIL  {description}\n      not implemented yet: {error}")
        except AssertionError as error:
            failed += 1
            print(f"FAIL  {description}\n      {error or 'wrong result'}")
        except Exception as error:
            failed += 1
            where = traceback.extract_tb(error.__traceback__)[-1]
            print(f"FAIL  {description}\n      {type(error).__name__} at line {where.lineno} of "
                  f"{Path(where.filename).name}: {error}")
        else:
            print(f"ok    {description}")
    print(f"\n{len(checks) - failed}/{len(checks)} checks passed")
    sys.exit(1 if failed else 0)
