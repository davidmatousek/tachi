#!/usr/bin/env python3
"""The observed re-run range of risk scores (Feature 488, FR-9 and S-9; pr1 §11). A maintainer's tool, not shipped.

    python3 tests/tools/score_variance.py --model ID --effort LEVEL --input threats.md RUN1/risk-scores.md RUN2/risk-scores.md ...

It prints, for each finding, the minimum and maximum CVSS and composite and the bands seen, and for the run set the
number of findings that changed band, the run count, the model, the effort, the date, the tachi version and the input's
SHA-256. Each file is one run over the same input, and is read by the reader that the next run uses.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no .pyc under scripts/ (ADR-049 D8)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

import tachi_parts  # noqa: E402
import tachi_scoring_rules as rules  # noqa: E402


def report(paths, *, model: str, effort: str, input_path: Path) -> str:
    """The report over ``paths``. A file that yields no scored row raises ``ValueError``."""
    runs, dates, versions = [], set(), set()
    for path in paths:
        scores = rules.read_baseline_scores(Path(path))
        if not scores.readable:
            raise ValueError("%s holds no scores (%s)" % (path, scores.reason))
        runs.append(scores.rows)
        stamp = tachi_parts.read_stamp(Path(path).read_text(encoding="utf-8"))
        versions.add(stamp["version"] if stamp else "unknown")
        dates.add(scores.frontmatter_date.isoformat() if scores.frontmatter_date else "unknown")
    lines = ["| Finding | Runs | CVSS min | CVSS max | Composite min | Composite max | Bands |",
             "|---------|------|----------|----------|---------------|---------------|-------|"]
    changed = 0
    for finding_id in sorted(set().union(*runs), key=tachi_parts.finding_sort_key):
        rows = [run[finding_id] for run in runs if finding_id in run]
        ranges = []
        for name in ("cvss_base", "composite"):
            values = [row.stored[name] for row in rows if row.stored.get(name) is not None]
            ranges += [str(min(values)), str(max(values))] if values else ["-", "-"]
        bands = list(dict.fromkeys(row.band or "-" for row in rows))   # in run order, each once
        changed += len(bands) > 1
        lines.append("| %s | %d | %s | %s |" % (finding_id, len(rows), " | ".join(ranges), ", ".join(bands)))
    lines += ["", "- Findings that changed band: %d" % changed, "- Runs (N): %d" % len(runs), "- Model: %s" % model,
              "- Effort: %s" % effort, "- Date: %s" % ", ".join(sorted(dates)), "- tachi version: %s" % ", ".join(sorted(versions)),
              "- Input SHA-256: %s" % hashlib.sha256(Path(input_path).read_bytes()).hexdigest(),
              "", "The observed range on this input. It covers scoring only, not the threat model's own variation."]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("risk_scores", nargs="+", help="one risk-scores.md for each run")
    parser.add_argument("--model", required=True, help="the exact model ID of the runs")
    parser.add_argument("--effort", required=True, help="the runs' effort setting")
    parser.add_argument("--input", required=True, help="the threats.md that every run scored")
    args = parser.parse_args(argv)
    try:
        print(report(args.risk_scores, model=args.model, effort=args.effort, input_path=args.input), end="")
    except (OSError, ValueError) as error:
        print("score_variance: %s" % error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
