from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parent.parent
LAW_FILE = PROJECT_ROOT / "law" / "housing_subsidy.catala_en"
STDLIB_DIR = PROJECT_ROOT / "_build" / "libcatala"
LAW_DIR = PROJECT_ROOT / "law"


def evaluate_household(annual_income: float | int, has_dependent_elderly: bool) -> dict[str, Any]:
    """Evaluates housing subsidy deterministically using Catala."""
    payload = {
        "household": {
            "annual_income": annual_income,
            "has_dependent_elderly": bool(has_dependent_elderly),
        }
    }
    cmd = [
        "catala",
        "interpret",
        "-I",
        str(LAW_DIR),
        f"--stdlib={STDLIB_DIR}",
        str(LAW_FILE),
        "--scope=HousingSubsidy",
        f"--input={json.dumps(payload, separators=(',', ':'))}",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"Catala execution failed ({proc.returncode}):\n{proc.stdout}\n{proc.stderr}")

    match = re.search(r"monthly_benefit\s*=\s*\$?([0-9]+(?:\.[0-9]+)?)", proc.stdout)
    if not match:
        raise ValueError(f"Could not parse monthly_benefit from Catala output:\n{proc.stdout}")

    return {
        "input": payload["household"],
        "monthly_benefit": float(match.group(1)),
        "raw_output": proc.stdout.strip(),
    }


def evaluate_from_llm_json(llm_json_str: str) -> dict[str, Any]:
    """Validates structured JSON produced by an LLM before deterministic evaluation."""
    data = json.loads(llm_json_str)
    if "annual_income" not in data or "has_dependent_elderly" not in data:
        raise KeyError("LLM JSON must include 'annual_income' and 'has_dependent_elderly'.")
    if not isinstance(data["has_dependent_elderly"], bool):
        raise TypeError("'has_dependent_elderly' must be a boolean.")
    if not isinstance(data["annual_income"], (int, float)) or isinstance(data["annual_income"], bool):
        raise TypeError("'annual_income' must be numeric.")

    return evaluate_household(
        annual_income=data["annual_income"],
        has_dependent_elderly=data["has_dependent_elderly"],
    )


if __name__ == "__main__":
    cases = [
        ("Standard eligible", '{"annual_income": 20000, "has_dependent_elderly": false}'),
        ("Caregiver eligible", '{"annual_income": 28000, "has_dependent_elderly": true}'),
        ("Caregiver over ceiling", '{"annual_income": 35000, "has_dependent_elderly": true}'),
    ]
    for label, raw_json in cases:
        res = evaluate_from_llm_json(raw_json)
        print(f"{label}: {res['monthly_benefit']:.2f} EUR/month | input={res['input']}")
