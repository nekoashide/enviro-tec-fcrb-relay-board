# Weak points of the original design

Rev A reproduces the original board as it is. None of the points below has been fixed.

How to read this list. I found no field failure data for this board, so nothing here is a measured failure rate. Each point is marked with what it rests on:

- **circuit**: follows from the schematic (patent FIG. 5) and arithmetic. See `reports/netlist_check.txt` and `reports/coil_drive.txt`.
- **datasheet**: a limit in the Omron G5LE datasheet.
- **maker**: the maker's own successor board (FRBii) changed this, which suggests they saw it as a problem. That is an inference from their manual, not a statement by them.
- **photo**: seen in photos of an original board.
- **judgement**: general experience with this kind of construction.

## 1. Nothing stops two speed relays being on together

Basis: circuit, photo, maker.

Each relay is a plain switch from the motor power tab (P6) to one motor lead. The relays fitted are changeover types, but their normally closed contacts are not connected to anything, so there is no chain that lets only one speed through. If two inputs are live, two motor leads are live.

Why it matters. A multi-speed PSC fan motor has one tapped winding. Putting line voltage on two taps at once puts both ends of the winding section between them at the same potential while the motor's own field is inducing a voltage in it. That section becomes a shorted turn. The current that flows is limited only by the winding's resistance, it passes through two relay contacts and the board, and it heats the winding quickly.

How it happens:

- The loose speed jumper (P18 to P17) is left on when a 3-speed switch or thermostat is connected. HIGH is then on permanently and any other selection adds a second lead. The original silkscreen warns about exactly this, which is the only protection there is.
- A thermostat fault or a wiring mistake calls two speeds.
- Briefly on every speed change. See point 2.

The check in `reports/netlist_check.txt` shows HIGH+LOW, HIGH+MED and all three leads live for these cases. The successor board's feature list says it "blocks all but the highest of multiple simultaneous speed commands".

On units with EC motors the relays switch a 24 V speed signal, not motor current, so this fault is not destructive there.

## 2. The old relay lets go later than the new one pulls in

Basis: circuit and datasheet limits. Depends on the capacitor value, which is not confirmed.

Each coil has a capacitor directly across it, fed through 300 ohm. When an input is removed the capacitor keeps the coil energised until it has discharged through the coil. When an input is applied the capacitor charges through 300 ohm, which is much faster. So on a direct change from one speed to another, the new contact can close before the old one opens.

| Capacitor | New relay closes after | Old relay opens after | Both closed for |
|---|---|---|---|
| 33 uF (fits the can seen in photos) | 11 to 31 ms | 26 to 107 ms | 0 to 96 ms |
| 330 uF (the number in the patent text) | 95 to 248 ms | 258 to 1028 ms | 10 to 932 ms |

The ranges come from not knowing where between the datasheet limits a given relay pulls in and drops out. With 33 uF an overlap is likely but not certain. With 330 uF it is certain and can last most of a second. During the overlap the motor sees the two-taps condition from point 1. Repeated for years this is contact wear and winding stress, not an instant failure.

## 3. The coils run at 86 % of rated voltage with no guaranteed margin

Basis: circuit, datasheet.

The 300 ohm resistor sits between the rectifier and the capacitor, so the capacitor never charges to the peak of the 24 VAC. It settles where the average current in equals the coil current. Simulated coil voltage:

| Control voltage | Coil voltage | Share of 24 V | Margin over the pull-in limit |
|---|---|---|---|
| 19.0 VAC | 16.1 V | 67 % | 10 % short |
| 21.6 VAC | 18.5 V | 77 % | 3 % |
| 24.0 VAC | 20.6 V | 86 % | 15 % |
| 29.0 VAC | 25.1 V | 105 % | 40 % |

The datasheet guarantees pull-in at 75 % of rated voltage (18 V) with the coil at 23 C. The board reaches that only above 21.1 VAC. A warm coil has higher resistance and needs more voltage for the same pull, so with the winding 50 C warmer the figure is 24.0 VAC, which is no margin at all at nominal. The maker's own manual treats 19 to 29 VAC as a healthy reading.

Most relays pull in well below the guaranteed limit, and a lightly loaded 25 VA transformer gives more than 24 V, so boards work. The weakness is that it depends on those two things. Low line voltage, a transformer loaded by valves and a heat contactor, and a hot cabinet all push the same way, and the symptom is a fan that will not start or a relay that chatters.

## 4. A tired capacitor turns a quiet relay into a chattering one

Basis: circuit, judgement.

With the capacitor open or dried out, the coil gets unsmoothed rectified pulses: 16.7 V average, falling to zero 120 times a second. That average is below the pull-in limit, so the relay may not close, or may buzz. A buzzing contact carrying motor current arcs and burns. The three capacitors are small general-purpose electrolytics next to the relays and the transformer, which are the warm parts of the board. Their temperature rating could not be read from the photos.

## 5. The heat output does not depend on the fan

Basis: circuit, maker.

W1 on the thermostat strip is a straight piece of copper to the HEAT tab (P22). No fan relay contact is in that path. If the thermostat calls for heat and no fan relay is closed, because of a thermostat fault, a relay that failed to pull in (point 3) or a fan that has stopped, the electric heat contactor is still energised. The unit then relies entirely on the heater's own limit switches. The successor board "energizes electric heat only when a fan speed is selected".

## 6. No fuse and no surge protection anywhere on the board

Basis: circuit, photo, maker.

There is no fuse in the primary, the secondary or the motor path, and no varistor.

- A short on the 24 V field wiring (thermostat cable, valve actuator, float switch lead) loads the transformer directly. The transformer is soldered to the board, and the manual's remedy for "no 24 V" is to return the board. Whether the B-2167B has an internal thermal cut-out is not known. If it has a one-shot type the result is the same: a wiring fault costs the whole board.
- The successor board has a 2 A fuse on the secondary and a transformer marked with internal thermal protection, and its troubleshooting table lists a blown fuse as the first cause of no 24 V.
- Nine identical tabs take the line. Supply on the wrong one (277 V on the 115 V tab, for example) over-volts the primary by more than double with nothing to open the circuit.

## 7. One tab style for everything, nothing keyed

Basis: photo, maker, judgement.

Line in, motor power, motor leads, 24 V and the speed inputs all use the same 0.250 inch push-on tab, 22 of them. Any wire fits any tab. The line-in tabs (P2 to P5) and the motor pick-off tabs (P7 to P10) sit in pairs with the same voltage label. The manual has to warn that motor power can only go to one voltage. The successor moved to keyed plug-in harnesses.

The tabs are also the mechanical weak point. Each is held by two solder joints that take the push and pull of every connector fitted or removed, and the same joints carry the motor current.

## 8. The relays are used at the edge of their ratings

Basis: datasheet, photo. I read one revision of the datasheet. An agency file or another revision may list more.

- The G5LE is rated 10 A resistive but 5 A inductive at 120 VAC. A fan motor is an inductive load with a starting surge.
- Its maximum switching voltage is 250 VAC, and that is what is printed on the relays in the photos. The board has a 277 V position. On 277 V units the contacts switch a voltage above the datasheet maximum.
- On EC-motor units the contacts switch only a small 24 V signal. The datasheet's reliability reference level is 100 mA at 5 VDC. A contact made for power can fail to conduct a few milliamps cleanly once its surface has filmed over, which shows up as an intermittent speed signal. How much current the EC motor input draws is not known to me.

The successor's manual gives its fan relays as 12 A.

## 9. Small transformer for the job

Basis: maker, judgement.

25 VA has to run the relay coils (under 1.5 VA with all three on), the thermostat, the valve actuators, the electric heat contactor and on some units the EC motor control. The successor comes in 30 VA and 50 VA versions. An overloaded transformer runs hot and its voltage sags, which feeds point 3.

## 10. Two small jumpers decide whether the unit runs at all

Basis: circuit, maker.

All of the 24 V load current returns through the JP2 shunt, a 2.54 mm header jumper. JP3, or the loose wire jumper, must be in place for any fan speed. A shunt that is lost, parked on one pin or left off after service gives a dead unit with a good board. The successor's troubleshooting table lists missing JP2 and JP3 among the causes of no 24 V.

## Things I could not establish

- Any failure statistics. I found none.
- The capacitor value and temperature rating.
- Whether the transformer has internal protection.
- Track widths and line-to-24 V spacing on the original. From a tilted photo the unused contact pin of each relay, which is live while the relay is off, looks about 2.5 to 3 mm from the nearest 24 V pad. That is an estimate from a photo and should be measured, not relied on.
- Whether the 24 V secondary is bonded to earth anywhere. The patent figure shows no earth connection. The successor has an EARTH terminal for this.

## What the original does well

For balance: full-wave rectification with a capacitor gives the relays smooth DC, the relays are sealed types, the low-voltage and line sides are separated by the transformer and the relays only, and there is no firmware. It is a simple board, and most of the list above comes from what was left out, not from what is there.
