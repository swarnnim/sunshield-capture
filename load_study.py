#!/usr/bin/env python3
"""Merge SunShield capture-app session JSONs and run the week-1 gate.

Usage:
    python3 load_study.py session1.json session2.json ...
    python3 load_study.py --demo          # synthetic smoke test, no files needed

Each session JSON comes from the capture app (index.html): subject id,
ita_repeats (5 values), protocol band. Demo-flagged sessions are refused
unless --allow-demo is passed, so synthetic data can never slip into the
real verdict.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "sunshield-prototype"))
from sunshield.repeatability import analyse, synthetic_dataset  # noqa: E402


def load_sessions(paths: list[str], allow_demo: bool) -> tuple[dict, dict]:
    measurements: dict[str, list[float]] = {}
    bands: dict[str, str] = {}
    for p in paths:
        data = json.loads(Path(p).read_text())
        subject = data["subject"]
        if data.get("demo") and not allow_demo:
            raise SystemExit(f"{p}: DEMO session refused (pass --allow-demo to include)")
        if subject in measurements:
            raise SystemExit(f"{p}: duplicate subject {subject!r} — one session per subject")
        repeats = [float(v) for v in data["ita_repeats"]]
        if len(repeats) != 5:
            raise SystemExit(f"{p}: expected 5 ITA repeats, got {len(repeats)}")
        measurements[subject] = repeats
        bands[subject] = data["protocol_band"]
    return measurements, bands


def print_report(measurements: dict, bands: dict) -> None:
    report = analyse(measurements, bands)
    v = report.verdict
    print(f"Subjects: {report.n_subjects} x {report.repeats_per_subject} repeats")
    print(f"sigma_w (noise floor): {report.sigma_w:.2f} deg ITA  (gate <= 2.00)")
    print(f"ICC(2,1):              {report.icc:.3f}          (gate >= 0.75)")
    print(f"SDC:                   {report.sdc:.2f} deg ITA  (trends claimed only beyond this)")
    print("Per-band sigma_w:")
    for band, sigma in sorted(report.per_band_sigma.items()):
        print(f"  {band:14s} {sigma:.2f}")
    print("Per-subject sigma:")
    for subject, sigma in sorted(report.per_subject_sigma.items()):
        print(f"  {subject:14s} {sigma:.2f}  (band {bands[subject]})")
    print(f"\nVERDICT: {'PASS — measurement claims allowed' if v.passed else 'FAIL — pivot to environment-only coach'}")
    for reason in v.reasons:
        print(f"  - {reason}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("sessions", nargs="*", help="session JSON files from the capture app")
    ap.add_argument("--demo", action="store_true", help="run on synthetic data (smoke test)")
    ap.add_argument("--allow-demo", action="store_true", help="include demo-flagged sessions")
    args = ap.parse_args()

    if args.demo:
        measurements = synthetic_dataset(noise_sigma=1.2, seed=42)
        from sunshield.repeatability import protocol_band
        bands = {s: protocol_band(sum(v) / len(v)) for s, v in measurements.items()}
        print("SYNTHETIC DEMO DATA — not a real verdict\n")
        print_report(measurements, bands)
        return

    if not args.sessions:
        ap.error("give session JSON files, or --demo")
    measurements, bands = load_sessions(args.sessions, args.allow_demo)
    print_report(measurements, bands)


if __name__ == "__main__":
    main()
