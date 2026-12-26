"""HUMANWRITE literal-constraint validator. No semantic or authorship inference."""
import argparse
import json
import sys
from pathlib import Path

VERSION = "5.0.0-beta.1"

def validate(contract, output):
    """Return explicit literal checks; reject malformed or unknown constraints."""
    if not isinstance(contract, dict) or not isinstance(output, str):
        raise ValueError("contract must be an object and output must be text")
    allowed = {"required_literals", "forbidden_literals", "min_words", "max_words", "exact_text"}
    if set(contract) - allowed:
        raise ValueError("unknown contract fields: " + ", ".join(sorted(set(contract) - allowed)))
    checks = []
    def record(name, ok, **details):
        checks.append({"check": name, "verdict": "PASS" if ok else "FAIL", **details})
    for key, present in [("required_literals", True), ("forbidden_literals", False)]:
        values = contract.get(key, [])
        if not isinstance(values, list) or any(not isinstance(x, str) or not x for x in values):
            raise ValueError(key + " must be a list of non-empty strings")
        for literal in values:
            record(key, (literal in output) == present, literal=literal)
    count = len(output.split())
    for key in ("min_words", "max_words"):
        if key in contract and (type(contract[key]) is not int or contract[key] < 0):
            raise ValueError(key + " must be a non-negative integer")
    if contract.get("min_words", 0) > contract.get("max_words", float("inf")):
        raise ValueError("min_words must not exceed max_words")
    if "min_words" in contract:
        record("min_words", count >= contract["min_words"], actual=count, limit=contract["min_words"])
    if "max_words" in contract:
        record("max_words", count <= contract["max_words"], actual=count, limit=contract["max_words"])
    if "exact_text" in contract:
        if not isinstance(contract["exact_text"], str):
            raise ValueError("exact_text must be a string")
        record("exact_text", output == contract["exact_text"])
    if not checks:
        raise ValueError("contract must define at least one actual check")
    return {
        "version": VERSION,
        "status": "PASS" if all(c["verdict"] == "PASS" for c in checks) else "FAIL",
        "word_count": count,
        "word_count_method": "Python whitespace split",
        "checks": checks,
        "limitations": "Literal constraints only. Does not verify semantic preservation, source truth, naturalness, authorship, disclosure compliance or claim relationships.",
    }

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    try:
        contract = json.loads(args.contract.read_text(encoding="utf-8"))
        # Preserve exact newline sequences for exact_text.
        with args.output.open(encoding="utf-8", newline="") as handle:
            report = validate(contract, handle.read())
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "ERROR", "message": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["status"] == "PASS" else 1

if __name__ == "__main__":
    sys.exit(main())
