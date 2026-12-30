# semi-replicate-2d-ua distribution

Version: 1.1.0

This package contains the reusable Codex skill for semi-replicating 2D game user-acquisition creatives, linked validation tools, and project adapter scripts.

## Contents

- `skill/SKILL.md` is the installable skill entrypoint.
- `skill/references/tool-and-acceptance-map.md` maps tools to workflow stages and P0/P1 checks.
- `skill/references/acceptance-checklist.md` is the release checklist.
- `skill/scripts/media_probe.py` and `skill/scripts/qc_report.py` provide portable media inspection and report generation.
- `project-adapters/` contains scripts extracted from the Dog Tree project. They are adapters and require a project-local configuration or asset layout.
- `VERSION` and `CHANGELOG.md` provide release tracking.

The package intentionally excludes project media and machine-specific absolute paths.
