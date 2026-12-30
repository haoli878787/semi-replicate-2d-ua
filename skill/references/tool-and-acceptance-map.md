# Tool and acceptance map

| Workflow stage | Reusable tool | Primary output | Acceptance linkage |
| --- | --- | --- | --- |
| Media inventory | `scripts/media_probe.py` | JSON media metadata | P0 video, audio and file checks |
| Reference and asset mapping | `project-adapters/build.py` as an adapter pattern | Configured asset manifest and playable | P0 structure, reproducibility |
| Offline preview | `project-adapters/verify.py` | Browser run, event log and screenshot | P0 offline, P1 polish |
| Rendering | `project-adapters/render.py`, `render_audio.py` | Repeatable preview or render | P0 structure, timing and sync |
| Audio event design | `project-adapters/sound_design_v2.py`, `impact_mix.py`, `voice_priority.py` | Aligned stems or mix | P0 sync, voice and audio safety |
| Visual polish | `project-adapters/scatter.py`, `shadow.py`, `soft_trail.py`, `coin_fix.py` | Adjusted scene effects | P0 transparency, P1 polish |
| QC report | `scripts/qc_report.py` | Versioned checklist | All P0/P1 checks |
| Packaging | `README.md`, `VERSION`, `CHANGELOG.md` | Distributable skill package | P0 reproducibility and handoff |

Adapter scripts may contain project-local paths. Before reuse, replace those paths with config variables and record the change in the QC report.

The authoritative thresholds remain in `SKILL.md`. This map only connects tools to the checks they help produce evidence for.
