# Banksman / slinger-signaller trainer (VR, WebXR)

Liebherr LTM 1070-4.2 on a gas-plant construction site. Runs in a browser and in Meta Quest 3 (hand tracking).

- UK hand signals (Health and Safety (Safety Signs and Signals) Regulations 1996, Sch. 1 Part IX; BS 7121)
- Line of Fire rules: drop zone, under boom, counterweight tail swing (3.46 m), pinch points, operator line of sight
- 2-leg grade 8 chain sling selection (EN 818-4 mode factors), pre-lift checklist, trial lift, wind limit, intruder scenario, final assessment report

Open: https://sim.lilab.ai

## VR (Quest 3, hand tracking)
- Panel on the left (poke with index finger): pre-lift checklist, sling Ø / leg length, hook on/off, report, reset, 3 m steps.
- Gestures are read from finger joint angles (hand-size independent). Lost tracking = no signal = crane stops (BS 7121: stop when signal ceases).
- Left hand on head is latched for 2 s (Quest often loses a hand above the head).
- Slew: point with index finger — crane slews toward where you point. Desktop ←/→ are relative to the current view.
- HUD shows command, wind, LMI, checklist, recognised hand shapes (Л/П) and operator messages; beeps on intruder and violations.

Load chart is an approximation from two datasheet points and must not be used for real lift planning.

## Languages and cranes
- UI, HUD, VR panel, messages and report in RU / EN / AZ (buttons in the bottom panel, "Language" on the VR panel).
- Crane choice: Liebherr LTM 1070-4.2 (mobile, 70 t) or Liebherr LR 1300.1 SX (crawler, 300 t, 42 m lattice main boom; dimensions from Liebherr data sheet 1006.02.07: tracks 9.67 m, pads 1.2 m, tail radius 6.99 m). Load charts are indicative only.
- Crawler travel: "Move forward / backward" (SSSR 1996 Sch.1 Part IX: both arms bent, palms up = towards signaller, palms down = away). Keys T / G. Run-over zone at moving tracks is a Line of Fire violation.
- "Slowly": free palm held still next to the signalling hand (VR) or Z / button (desktop) — 30 % speed.
