"""Day 24, Challenge 2: quality gates. A change may merge only if the answers are still good enough.

Tests prove the code does what we wrote. A quality gate proves the ANSWERS are still good: it measures
the RAG assistant, the Text-to-SQL assistant and the knowledge base, compares each number with a limit
the client agreed, and fails the build when a "fail" limit is broken. A "warn" limit is reported only.
"""
from __future__ import annotations

import json
from pathlib import Path

RULES_PATH = Path("config/gates.json")


def load_rules(path: Path = RULES_PATH) -> dict:
    """Given. {gate name: {"min" or "max": number, "level": "fail" or "warn", "why": text}}."""
    return json.loads(Path(path).read_text(encoding="utf-8"))["gates"]


# ---------- Challenge 2 ----------

def check(name: str, value, rule: dict) -> dict:
    """One gate. Compare one measured value with its rule."""
    bounds = [bound for bound in ("min", "max") if bound in rule]
    if len(bounds) != 1:
        raise ValueError(f"Gate '{name}' must define exactly one of min or max")
    level = rule.get("level", "fail")
    if level not in ("fail", "warn"):
        raise ValueError(f"Gate '{name}' has an invalid level: {level}")

    bound = bounds[0]
    threshold = rule[bound]
    limit = f">= {threshold}" if bound == "min" else f"<= {threshold}"
    ok = value is not None and (value >= threshold if bound == "min" else value <= threshold)
    return {"gate": name, "value": value, "limit": limit, "level": level, "ok": ok}


def run_gates(measures: dict, rules: dict) -> list[dict]:
    """Every gate in rules, in the order of rules."""
    return [check(name, measures.get(name), rule) for name, rule in rules.items()]


def verdict(results: list[dict]) -> tuple[str, int]:
    """The build's answer, and the exit code CI reads."""
    failures = sum(not result["ok"] and result["level"] == "fail" for result in results)
    warnings = sum(not result["ok"] and result["level"] == "warn" for result in results)
    if failures:
        return f"RED: {failures} gate(s) failed", 1
    if warnings:
        return f"GREEN with {warnings} warning(s)", 0
    return "GREEN", 0
