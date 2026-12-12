# Rev A: reproduction of the original fan coil relay board (FCRB)

Part of [this repository](../README.md). The reworked version is [rev C](../rev-c/).

This is a reproduction of the original fan coil relay board, silkscreen `PN PC-01-4000`, assembly `63-2068-0001`, as fitted to Enviro-Tec, Titus and Krueger fan coil units. Rev A copies the original circuit and changes nothing. Its weak points are written up in [WEAKNESSES.md](WEAKNESSES.md) and are left in on purpose.

Nothing here has been built or tested. It is a thought exercise, not a certified part, and the board carries line voltage up to 277 V.

## Which board this is

Three part numbers are in play and they are not the same thing.

| What | Number | Notes |
|---|---|---|
| Original board | PC-01-4000, assembly 63-2068-0001 | Blue board marked Johnson Controls, three relays, 25 VA transformer. This is what rev A reproduces. The Krueger manual (2020) has figures of a "current" and an "obsolete" version of this board. I could only read the text of that manual, so I do not know how the two differ. |
| Successor board | PC-01-0134 (FRBii, 30 VA) | Green board, four relays, fuse, plug connectors. Replaces the original. |
| What sellers list today | 66-13060-01, 66-13060-02 | Listed as "Board for PC-01-4000" or "fan coil relay board" at $713 to $833. |

The retrofit guide numbers its kits -01 for PSC motors, -02 for EC motors and -03 for 3-speed EC motors, and the one seller photo I found of 66-13060-01 shows the green successor board with a wire harness. So an order for 66-13060-02 today most likely delivers the successor board as a retrofit kit for EC-motor units. I did not find a photo of what ships under -02 itself, so that is a reading of the evidence and not a confirmed fact.

I reproduced the original blue board because it is the original, because its schematic is public (see below), and because the two photos I found of the successor show parts I could not read well enough to copy.

## Where the circuit comes from

The maker applied for a patent on this board. The application, US 2009/0243535 A1 "Multi-Input Relay Board" (Johnson Controls, filed 2008, abandoned 2010), includes the full schematic as FIG. 5 and states the resistor value. That figure is the basis of the netlist. Everything else was used to check it.

| Item | Value used | Basis | Confidence |
|---|---|---|---|
| Circuit topology | bridge, series resistor, capacitor across coil, one plain contact per speed | patent FIG. 5 | high |
| No interlock between the relays | normally closed contacts unused | patent FIG. 5, and the copper on the solder side photo runs from one contact pin of each relay straight to its own motor tab | high |
| Relays | Omron G5LE-14, 24 VDC coil | printed on the parts in the photos | high |
| R1 to R3 | 300 ohm | patent text, and the colour bands read orange black brown gold | high |
| D1 to D12 | 1N400x, drawn as 1N4004 | body style and partial marking in the photos | medium |
| C1 to C3 | 33 uF 50 V | NOT confirmed. The patent says "a 330 capacitance capacitor" with no unit. The part on the board is a small can, about 5 to 6.3 mm across, which is too small for 330 uF at a usable voltage. | low |
| Transformer | 25 VA, primary 0-120-208-230-277 V, secondary 24 V | label "Signal Transformer B-2167B, 0 120 208 230 277" in a photo, "25 VA" in the manuals | high for ratings, low for the pin layout |
| Terminal names and order | S1 S2 R, C C Y1, W1 Y2 G, H M L | Krueger and Titus manuals | high for the order, medium for left-to-right direction |
| Tab numbers and names | P1 to P22 | silkscreen in the photos | high |
| JP2 (S1 to C) | as drawn | patent FIG. 5 and manual | high |
| JP3 and the G terminal | G and tab P18 on one net, JP3 joins it to R | Krueger manual only. In the patent figure P18 sits directly on R and G has no copper. | medium |
| JP1 | a loose wire jumper between tab P18 and one speed tab, not a board part | manuals | high |
| Which relay is which speed | RL1 high, RL2 medium, RL3 low | faint copper in the solder side photo | medium |

## What is a copy and what is not

The circuit is the original circuit. The physical board is an approximation.

- Board size is taken as 152.4 mm square (6.0 in) from the scale of the parts in one top-down photo. It could be off by a few millimetres.
- Part and connector positions are scaled from the same photo. Expect errors of 1 to 2 mm. The six mounting holes are placed the same way and must be measured on a real board or enclosure before ordering.
- The transformer footprint is an estimate: two rows of six pins about 32 mm apart, primary pins 1, 3, 4, 5, 6 as 0, 120, 208, 230, 277 V (seen in a photo), secondary assumed on pins 8 and 11. There is no public datasheet for the B-2167B. Fit the footprint to whatever transformer you can actually get.
- The copper routing is mine. It follows the same idea as the original (motor power on the component side, the rest of the line voltage on the solder side) but it is not a copy of the original artwork.
- The silkscreen uses the original terminal names and warnings so wiring diagrams still apply. It does not carry the maker's name or approval marks, and it says "REPRODUCTION REV A, NOT AN OEM PART, UNTESTED".

## Files

| Path | What |
|---|---|
| `docs/schematic.png`, `.pdf` | Schematic of the original circuit, redrawn |
| `docs/layout_xray.png` | Both copper layers seen from the component side |
| `docs/render_top_from_gerbers.png`, `render_bottom_from_gerbers.png` | Pictures made by reading the Gerber files back |
| `fab/` | Gerber and drill files, two layers, 152.4 x 152.4 mm |
| `bom.csv`, `netlist.csv`, `placement.csv` | Parts, nets with the basis for each, pad positions |
| `reports/netlist_check.txt` | Netlist against the patent figure and manual, and what the circuit does in each setup |
| `reports/coil_drive.txt` | Simulation of the relay coil supply |
| `reports/drc_report.txt` | Spacing and connectivity check of the layout |
| `src/` | The scripts that generate all of the above |
| `WEAKNESSES.md` | Weak points of the original design |

## Checks that were run

| Check | Result |
|---|---|
| Netlist against patent FIG. 5 and the manual | 42 of 42 pass |
| Behaviour in 15 setups (jumpers, thermostat types, float switch, fault cases) | all as predicted from the schematic, including the four that show a weakness |
| Layout rule check | 0 errors. Smallest gaps found: line to 24 V 3.35 mm, between line nets 4.06 mm, across an open relay contact 2.0 mm, 24 V to 24 V 0.62 mm, copper to mounting hole 2.8 mm |
| Gerber read-back | six layers and both drill files parse, 128 plated holes and 6 mounting holes, pictures looked at |
| Coil supply simulation | 20.6 V on a 24 V coil at 24.0 VAC, see WEAKNESSES.md |

Layout numbers: 123 pads, 26 nets, 50 parts, about 1990 mm of track, 5 vias, 1 oz copper, line tracks 2.0 mm wide, 24 V tracks 0.8 and 1.0 mm.

What the checks do not show: that the board fits the enclosure, that the transformer footprint matches a real part, or that anything works when powered. The simulation treats the coil as a resistor and uses datasheet limit values, not measured relays.

## Before anyone builds this

1. Measure an original board: outline, six hole positions, tab positions, transformer pins.
2. Measure C1 on an original, or read its marking.
3. With a meter on an original, check that G and P18 are connected with JP3 off, and that each relay's unused contact pin goes nowhere.
4. Choose a transformer and redraw its footprint.
5. Read WEAKNESSES.md. Rev A has all of them.

## Sources

- Patent application with the schematic: https://patents.google.com/patent/US20090243535A1/en
- Krueger FCRB installation manual: https://www.krueger-hvac.com/file/10256/FCRB_IOM.pdf
- Titus FCRB to FRBii retrofit guide: https://www.titus-hvac.com/file/12974/FCRB%20to%20FRBii%20Retrofit%20Guide%20-%20Titus.pdf
- Titus FRBii manual (the successor): https://www.titus-hvac.com/file/12002/FCU%20Fan%20Relay%20Board%20FRBii%20IOM%20-%20Titus.pdf
- Photos of an original board, both sides (sold listing, photos belong to the seller and are not copied here): https://www.ebay.com/itm/206692442206
- Photo of the successor board: https://www.ebay.com/itm/135494194428
- Omron G5LE datasheet: https://www.farnell.com/datasheets/2182434.pdf
- Seller listings: https://www.supplyhouse.com/ENVIRO-TEC-66-13060-02-Fan-Coil-Relay-Board-66-13060-02 , https://tcisupply.com/shop/enviro-tec-66-13060-02-fan-coil-relay-board/ , https://jacksonsystems.com/product/enviro-tec-66-13060-01-fan-relay-board/ , https://www.stromquist.com/itemdetail/66-13060-01
