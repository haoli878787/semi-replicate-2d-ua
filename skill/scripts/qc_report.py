from __future__ import annotations
import json, sys
from datetime import datetime, timezone
from pathlib import Path

CHECKS = [
    ("P0", "structure", "Key events, CTA and end card are present and ordered"),
    ("P0", "timing", "Hard beats are within the approved frame tolerance"),
    ("P0", "video", "Resolution, frame rate and full decode pass"),
    ("P0", "transparency", "Transparent assets have no visible edge defects"),
    ("P0", "text", "Subtitles, numbers and CTA are readable and correct"),
    ("P0", "sync", "Effects and voice are aligned to event timecodes"),
    ("P0", "audio", "No clipping, broken tracks or truncated tail"),
    ("P0", "offline", "Offline preview has no external network dependency"),
    ("P0", "reproducibility", "Config, assets, scripts and run instructions are included"),
    ("P1", "polish", "Anchors, layers, compression and handoff quality are acceptable"),
]

def make_report(output: Path, version: str) -> None:
    lines = [f"# QC report", "", f"- Version: {version}", f"- Generated: {datetime.now(timezone.utc).isoformat()}", "", "| Priority | Check | Status | Evidence |", "| --- | --- | --- | --- |"]
    for priority, key, label in CHECKS:
        lines.append(f"| {priority} | {label} | TODO | Add command, path, frame or observation |")
    lines += ["", "P0 items must be PASS before delivery. Record failed checks and known limitations explicitly.", ""]
    output.write_text("\n".join(lines), encoding="utf-8")

if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        raise SystemExit("usage: qc_report.py <output.md> [version]")
    make_report(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) == 3 else "unversioned")
