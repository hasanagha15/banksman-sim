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
