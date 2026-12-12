# Rev C: the original circuit reworked against its weak points

Rev C keeps everything a technician touches the same as the original PC-01-4000 (and as [rev A](../rev-a/)): the 152.4 mm square outline, the six mounting holes, all 22 push-on tabs with their names, the 12-way thermostat strip, JP2 and JP3. It wires the same way. What changes is on the inside.

Not built, not tested, no safety certification. The transformer footprint is still the rev A estimate.

![Rev C mockup](docs/mockup_rear.png)

![Rev C mockup, top](docs/mockup_top.png)

The mockups are 3D renders generated from the design files (board texture from the Gerbers, parts from the placement). They show intent, not a built board.

## What changed and why

Numbers in the first column refer to [the weaknesses list](../rev-a/WEAKNESSES.md).

| Weak point | Rev A (original) | Rev C |
|---|---|---|
| 1. Two speeds can be live together | Each relay joins motor power to its own lead. Normally closed contacts unused. | The relays are chained through their normally closed contacts: P6 to RL1, RL1's rest side to RL2, RL2's rest side to RL3. A relay that pulls in takes the feed away from every lower speed. Only one motor lead can be live, and the highest speed called wins. Checked for every combination of H, M, L calls and jumper positions. |
| 2. Overlap on each speed change | Old relay releases after the new one closes (0 to 96 ms, or up to 0.9 s) | Cannot happen. Each relay is one changeover contact, which cannot touch both sides at once, and the chain runs through those contacts. Coil timing no longer matters. |
| 3. Coil at 86 % with no margin | 300 ohm, 20.6 V on the coil, pull-in guaranteed only above 21.1 VAC (24.0 VAC hot) | 120 ohm, 24.6 V on the coil at 24.0 VAC. Operate limit reached at 16.7 VAC cold and 19.4 VAC hot. |
| 4. Capacitor ageing | Small general-purpose electrolytics | 47 uF 63 V 105 C types. A red LED across each coil shows whether the coil has voltage, so a relay that buzzes with its LED lit points at the capacitor. |
| 5. Heat output ignores the fan | W1 is a straight wire to the HEAT tab | W1 reaches the HEAT tab only through a fourth relay, RL4, which is energised only while H, M or L is live. No fan call, no heat. Yellow LED shows it. |
| 6. No fuse | Nothing | A resettable fuse (1.35 A hold) in the 24 V secondary. A shorted thermostat cable or valve lead trips it and it recovers when the short is removed. Transformer specified with internal thermal protection. |
| 8. Relays at the edge of their ratings | G5LE: 5 A inductive, 250 VAC maximum, on a board with a 277 V position | TE RT1 16 A changeover relays (RTD14024, sealed). Datasheet: 400 VAC maximum switching voltage, UL 20 A 250 VAC on both contact sides, 1 hp 240 VAC on the normally open side. |
| 9. Small transformer | 25 VA | 30 VA specified, same footprint estimate |
| 10. Jumpers decide whether the unit runs | No indication | A green LED shows 24 V present after the fuse and after JP2 or the float switch. If it is dark, the problem is supply, fuse, JP2 or the float switch, not the relays. |

## What rev C does not fix

- **7. The tabs.** Still 22 identical unkeyed push-on tabs, because keeping them is what makes the board wire like the original. A wire can still go on the wrong tab.
- **Wrong line tap.** Supply on the wrong voltage tab still over-volts the transformer primary. There is no primary fuse and no surge protection. A thermally protected transformer may survive it, but that is the transformer's doing, not the board's.
- **EC-motor units.** There the contacts carry only a small signal. The RT1's 16 A silver-nickel contacts are a poor match for a few milliamps. Rev C is aimed at PSC units, where the relays carry motor current.
- **Earth bond.** The successor board has an EARTH terminal for the 24 V secondary. Rev C does not add one.
- **The heat interlock follows the call, not the air.** RL4 closes when a fan speed is called. It does not prove the fan is turning. And with the speed jumper on HIGH and JP3 in place, H is always live, so heat is always enabled in that setup, as on the original.

## Things that behave differently from the original

- Two speeds called at once gives the higher speed only, instead of both leads.
- On a speed change there is a short gap with no lead connected (the travel time of a relay contact) instead of an overlap.
- Motor current for LOW passes through three contacts in series (RL1 rest, RL2 rest, RL3 make), for MED through two.
- The heat tab is dead unless a fan speed is called. A unit wired to call heat without a fan call will not heat.
- At 29 VAC the coils see 125 % of rated voltage (rev A: 105 %). That is the price of pulling in reliably at 19 VAC with a simple resistor supply. Check it against the relay's operating-range chart, which I could not read from the datasheet text.

## Checks that were run

| Check | Result |
|---|---|
| Netlist: unchanged parts against rev A, changed parts against the intent | 54 of 54 pass |
| Behaviour in 17 setups | all as intended, including the four that were weaknesses in rev A |
| Every combination of H, M, L calls and speed-jumper positions (32) | never more than one motor lead live |
| Layout rule check | 0 errors. Smallest gaps: line to 24 V 3.7 mm, between line nets 4.06 mm, across an open relay contact 2.6 mm, 24 V to 24 V 0.64 mm |
| Gerber read-back | six layers and both drill files parse, 179 plated holes and 6 mounting holes, pictures looked at |
| Coil supply simulation | see `reports/coil_drive.txt` |

Layout numbers: 174 pads, 38 nets, 68 parts, about 2050 mm of track, 5 vias, two layers, 1 oz copper. No 24 V copper runs between the coil pins and the contact rows of the speed relays, and no copper sits on the component side under the transformer.

The same limits apply as for rev A: the checks compare the design with itself and with the documents. They do not show that it fits an enclosure or works when powered. The simulation treats coils as resistors.

## Before anyone builds this

1. Everything on rev A's list (measure an original, choose a real transformer and redraw its footprint).
2. Check the relay pins against the pad pattern. The pattern comes from the drawing of the two-pole RT2, with both pin columns joined on the board. I believe the 16 A single-pole RT1 uses the same eight positions with two pins per contact, but I could not read its drawing. The two-pole RTE24024 (8 A per pole, poles in parallel here) fits the pattern for certain.
3. Check the resettable fuse's lead spacing and choose its hold current for the transformer actually used.
4. Bench-test the chain and the heat relay at 19, 24 and 29 VAC before connecting a motor.

## Files

Same layout as rev A, plus `docs/mockup_*.png` and `src/render3d/` (the three.js scene that makes the mockups).
