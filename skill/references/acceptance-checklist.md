# Acceptance checklist

## P0 release gate

- [ ] Key event order, opening hook, upgrade or turn, CTA and end card match the approved event table.
- [ ] Hard beats are within ±2 frames and ordinary events within ±4 frames unless the approved spec overrides them.
- [ ] Final file fully decodes and has the required video and audio tracks.
- [ ] Transparent assets pass light, dark and in-scene inspection.
- [ ] Text, cards, numbers and CTA are readable and correct.
- [ ] Event audio is within ±2 frames. Voice starts are within 80 ms by default.
- [ ] Voice remains intelligible and peak level is at or below -1 dBFS by default.
- [ ] Offline preview has no external requests and the tested interaction path is recorded.
- [ ] Config, scripts, source assets, commands and handoff notes are present.

## P1 review

- [ ] Anchors and layer order remain continuous.
- [ ] Drops, currency, trails and camera motion look intentional.
- [ ] Compression preserves text and key frames.
- [ ] Final upload folder contains only the approved version.

Record evidence beside every item. A queued render or screenshot alone is not completion evidence.
