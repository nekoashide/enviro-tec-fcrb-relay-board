# Enviro-Tec fan coil relay board: a reproduction and a reworked revision

> **Line voltage.** These boards carry up to 277 V. Both revisions are unbuilt, untested thought exercises with no safety certification. This is not a Johnson Controls, Enviro-Tec, Titus or Krueger product and is not affiliated with them or with any seller named here.

This repository explores the capabilities of Fable, Anthropic's Claude Fable model, to reverse-engineer a hardware design from public material, say where it is weak, and rework it. Both revisions were produced in one conversation, in a session configured for `claude-fable-5-2`. The model worked from seller listings, the maker's manuals, photos of a used board and the maker's own abandoned patent application. A person set the goals and approved each step. Nobody has built or tested either board. It follows an earlier exercise on a [Carrier fan-coil relay board](https://github.com/nekoashide/carrier-0170307h23-relay-board).

The subject is the fan coil relay board sold today as Enviro-Tec 66-13060-02 for about $810 to $833. The original board has no logic on it: a 25 VA transformer, three relays, twelve diodes, three resistors, three capacitors, 22 push-on tabs and a terminal strip.

![Rev C mockup](rev-c/docs/mockup_rear.png)

## The two revisions

| | [Rev A](rev-a/) | [Rev C](rev-c/) |
|---|---|---|
| Goal | Reproduce the original circuit exactly, weak points included | Same outline, tabs and terminals, reworked against those weak points |
| Speed relays | Omron G5LE-14, each one a plain switch to its own motor lead | TE RT1 16 A, chained so only one lead can be live |
| Two speeds called at once | Two motor leads live | Highest speed only |
| Coil voltage at 24.0 VAC | 20.6 V (86 %) | 24.6 V (102 %) |
| Lowest control voltage with guaranteed pull-in, cold / hot coil | 21.1 / 24.0 VAC | 16.7 / 19.4 VAC |
| Heat call with no fan call | Heat output on | Heat output off (fourth relay) |
| Protection on the 24 V side | None | Resettable fuse |
| Indicators | None | 24 V present, one per speed relay, heat enabled |
| Netlist checks | 42 of 42 | 54 of 54 |
| Layout rule check | 0 errors | 0 errors |

There is no rev B. The letters follow the Carrier repository, where A is the copy and C is the hardened version.

The original design's weak points are written up in [rev-a/WEAKNESSES.md](rev-a/WEAKNESSES.md). They are engineering judgement from the circuit, the relay datasheet and what the maker changed on its successor board. I found no field failure data.

## The maker's own versions, part numbers and motors

The part number in a seller's listing does not name one board. Three things are mixed together.

**The boards.**

| Board | Marking | What it is |
|---|---|---|
| FCRB, "fan coil relay board" | PN PC-01-4000, assembly 63-2068-0001 | The original. 25 VA transformer, three relays, push-on tabs for everything. A 2020 Krueger manual shows a "current" and an "obsolete" version of it and says it was previously labelled Johnson Controls. I could only read that manual's text, so I do not know how the two differ. |
| FRBii, "fan relay board 2" | PC-01-0134 (30 VA, kit PK-FCU030-0) and PC-01-0135 (50 VA, kit PK-FCU050-0) | The successor. Four relays (fan relays rated 12 A), a fuse on the 24 V side, plug-in harness connectors, an earth terminal. Its manual says it blocks all but the highest of several speed commands and enables electric heat only when a fan speed is selected. |

**The kits.** The retrofit guide for swapping an FCRB for an FRBii numbers the kits by motor type: `-01` for PSC motors, `-02` for EC motors, `-03` for 3-speed EC motors. The board in the kit is the same. The harnesses differ. Sellers list 66-13060-01 as "Board for PC-01-4000" and 66-13060-02 as "fan coil relay board", and the one seller photo I found of -01 shows the green FRBii with a harness. So 66-13060-02 most likely ships as the FRBii kit for EC-motor units. I found no photo of -02 itself, so treat that as a reading of the evidence.

**The motors.** The same board serves three kinds of fan motor, and what the relays actually switch is different in each. This comes from the wiring steps in the retrofit guide.

| Unit | What feeds the MTR PWR tab | What the relay contacts carry |
|---|---|---|
| PSC motor (-01) | A wire jumper from the line tab that matches the supply voltage | Line voltage and the full motor current, to the motor's HIGH, MED and LOW winding leads |
| EC motor (-02) | A wire from the motor's own connector | A control signal from the motor, routed back to one of its three speed inputs. As far as the guide shows, the motor's line power does not pass through the relays. The guide does not say what the signal is. |
| 3-speed EC motor (-03) | A jumper from 24 VAC R | 24 VAC, to one of the motor's three speed inputs |

This matters for the weaknesses. Two relays closed at once is destructive on a PSC motor, where it shorts part of the winding, and harmless on the EC wirings. A contact built for amps switching a small signal is a reliability question on the EC wirings and not on PSC.

Rev A, like the original, works with all three wirings. Rev C wires the same way but is aimed at PSC units. See its README for why.

## How the circuit was established

The maker applied for a patent on the original board: US 2009/0243535 A1, "Multi-Input Relay Board", Johnson Controls, filed 2008 and abandoned in 2010. FIG. 5 of that application is the complete schematic, and the text gives the resistor value. The netlist was read from that figure and checked against the Krueger and Titus manuals and against photos of both sides of a used board, including the resistor colour bands and the copper running from each relay to its motor tab. [rev-a/README.md](rev-a/README.md) lists each item with its basis and a confidence level, and says what is estimated (board size, hole and part positions, the transformer footprint) and what is not known (the capacitor value).

## Layout of this repository

| Path | What |
|---|---|
| `rev-a/` | The reproduction: schematic, Gerbers, BOM, netlist, reports, scripts, and `WEAKNESSES.md` |
| `rev-c/` | The reworked board: the same set, plus mockup renders |

Each revision's `src/` holds the Python that generated everything in it: the design table, a grid autorouter, a rule checker, the Gerber writer, the netlist and behaviour check and the coil simulation.

## Sources

- Patent application with the schematic: https://patents.google.com/patent/US20090243535A1/en
- Krueger FCRB manual: https://www.krueger-hvac.com/file/10256/FCRB_IOM.pdf
- Titus FCRB to FRBii retrofit guide: https://www.titus-hvac.com/file/12974/FCRB%20to%20FRBii%20Retrofit%20Guide%20-%20Titus.pdf
- Titus FRBii manual: https://www.titus-hvac.com/file/12002/FCU%20Fan%20Relay%20Board%20FRBii%20IOM%20-%20Titus.pdf
- Photos of an original board (sold listing, not copied here): https://www.ebay.com/itm/206692442206
- Photo of the successor board: https://www.ebay.com/itm/135494194428
- Omron G5LE datasheet: https://www.farnell.com/datasheets/2182434.pdf
- TE RT1 datasheet: https://docs.rs-online.com/5515/A700000015391793.pdf
- Seller listings: https://www.supplyhouse.com/ENVIRO-TEC-66-13060-02-Fan-Coil-Relay-Board-66-13060-02 , https://tcisupply.com/shop/enviro-tec-66-13060-02-fan-coil-relay-board/ , https://jacksonsystems.com/product/enviro-tec-66-13060-01-fan-relay-board/ , https://www.stromquist.com/itemdetail/66-13060-01

## Licence

MIT. See [LICENSE](LICENSE).
