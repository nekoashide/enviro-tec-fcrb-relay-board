"""Coil supply of one FCRB relay channel: 24 VAC -> four-diode bridge -> 300 ohm -> capacitor across the coil.
Time-stepped, ideal diodes with 0.7 V drop each, coil taken as a pure resistance (its inductance is ignored).
Thresholds are the Omron G5LE datasheet limits for the 24 VDC coil: must operate at 18 V or less (75 %),
must release at 2.4 V or more (10 %), both at 23 C. Real relays pull in and drop out somewhere between."""
import math, sys

R, RCOIL, F = 300.0, 1440.0, 60.0
DT = 2e-5


def run(vac, c, rcoil=RCOIL, t_on=0.0, t_off=None, t_end=1.2, phase=0.0, v0=0.0):
    vp = vac * math.sqrt(2)
    v = v0; t = 0.0; out = []
    while t < t_end:
        on = t >= t_on and (t_off is None or t < t_off)
        src = abs(vp * math.sin(2 * math.pi * F * t + phase)) - 1.4 if on else -1.0
        i_in = max(0.0, (src - v) / R)
        v += DT * (i_in - v / rcoil) / c
        out.append((t, v))
        t += DT
    return out


def steady(vac, c, rcoil=RCOIL):
    tr = run(vac, c, rcoil, t_end=1.5 if c > 1e-4 else 0.6)
    tail = [v for t, v in tr if t > tr[-1][0] - 1 / F]
    return sum(tail) / len(tail), min(tail), max(tail)


def t_cross(tr, level, rising, t0=0.0):
    for t, v in tr:
        if t < t0: continue
        if (rising and v >= level) or (not rising and v <= level): return t - t0
    return None


lines = []
P = lines.append
P('Coil supply of one relay channel (bridge, 300 ohm, capacitor across a 1440 ohm coil)')
P('')
P('1. Steady coil voltage against control voltage. Limit to pull in: 18.0 V (12.5 mA) at 23 C.')
P('   VAC   mean V   ripple V (33 uF)   mean V (330 uF)   % of 24 V   coil mA   margin over 12.5 mA')
for vac in (19.0, 21.6, 24.0, 26.4, 29.0):
    m, lo, hi = steady(vac, 33e-6); m2, lo2, hi2 = steady(vac, 330e-6)
    P(f'   {vac:4.1f}   {m:5.1f}    {lo:4.1f} to {hi:4.1f}       {m2:5.1f}             {100*m/24:3.0f} %     {1000*m/RCOIL:4.1f}     {100*(m/RCOIL/0.0125-1):+4.0f} %')
P('')
P('2. Same with the coil hot (winding resistance up 20 %, about 50 C above 23 C). The current needed to')
P('   pull in stays 12.5 mA, so the voltage needed rises to 21.6 V.')
P('   VAC   mean V   coil mA   margin over 12.5 mA')
for vac in (21.6, 24.0, 26.4):
    m, lo, hi = steady(vac, 33e-6, RCOIL * 1.2)
    P(f'   {vac:4.1f}   {m:5.1f}    {1000*m/(RCOIL*1.2):4.1f}     {100*(m/(RCOIL*1.2)/0.0125-1):+4.0f} %')
P('')
P('3. Lowest control voltage that still reaches the pull-in limit:')
for label, rc in (('coil at 23 C', RCOIL), ('coil hot (+20 % resistance)', RCOIL * 1.2)):
    lo_, hi_ = 15.0, 30.0
    for _ in range(18):
        mid = (lo_ + hi_) / 2
        if steady(mid, 33e-6, rc)[0] / rc >= 0.0125: hi_ = mid
        else: lo_ = mid
    P(f'   {label:28s} {hi_:4.1f} VAC')
P('   The FCRB manual accepts 19 to 29 VAC as a good reading between P20 and P19.')
P('')
P('4. Timing at 24 VAC. On: time for the coil voltage to rise to a level after the input is applied.')
P('   Off: time to fall to a level after the input is removed. Add up to 10 ms (operate) or 5 ms (release) of armature travel.')
for c in (33e-6, 330e-6):
    on = run(24.0, c, t_end=1.0)
    m = steady(24.0, c)[0]
    off = run(24.0, c, t_on=0.0, t_off=0.0, t_end=3.0, v0=m)
    P(f'   capacitor {c*1e6:.0f} uF:')
    P('     rise to 12 V {:.0f} ms, to 14.4 V {:.0f} ms, to 18 V {:.0f} ms'.format(*[1000 * t_cross(on, lv, True) for lv in (12.0, 14.4, 18.0)]))
    P('     fall to 12 V {:.0f} ms, to 7.2 V {:.0f} ms, to 2.4 V {:.0f} ms'.format(*[1000 * t_cross(off, lv, False) for lv in (12.0, 7.2, 2.4)]))
    t_on_fast = t_cross(on, 12.0, True); t_on_slow = t_cross(on, 18.0, True) + 0.010
    t_off_fast = t_cross(off, 12.0, False); t_off_slow = t_cross(off, 2.4, False) + 0.005
    P(f'     speed change with both inputs switched at the same instant: the new relay closes {1000*t_on_fast:.0f} to {1000*t_on_slow:.0f} ms later,')
    P(f'     the old one opens {1000*t_off_fast:.0f} to {1000*t_off_slow:.0f} ms later. Both contacts closed for {1000*max(0.0, t_off_fast - t_on_slow):.0f} to {1000*(t_off_slow - t_on_fast):.0f} ms.')
P('   (bracket used: pull-in somewhere between 12 V and 18 V, drop-out somewhere between 12 V and 2.4 V)')
P('')
tr = run(24.0, 33e-6, t_end=0.6); vp = 24.0 * math.sqrt(2)
acc = 0.0; n = 0
for t, v in tr:
    if t > 0.6 - 2 / F:
        i = max(0.0, (abs(vp * math.sin(2 * math.pi * F * t)) - 1.4 - v) / R); acc += i * i; n += 1
irms = math.sqrt(acc / n); m = steady(24.0, 33e-6)[0]
P(f'5. Dissipation at 24 VAC: resistor {irms**2*R:.2f} W (current through it is pulsed, {1000*irms:.1f} mA rms), coil {m*m/RCOIL:.2f} W.')
P('')
P('6. With the capacitor open circuit (dried out) the coil sees unsmoothed full-wave pulses:')
vals = [max(0.0, abs(vp * math.sin(2 * math.pi * k / 2000)) - 1.4) * RCOIL / (R + RCOIL) for k in range(2000)]
P(f'   mean {sum(vals)/len(vals):.1f} V, falling to zero 120 times a second. The mean is below the 18 V pull-in limit, so the relay')
P('   may fail to pull in, or buzz, with a capacitor that has lost its capacitance.')
open('out/coil_drive.txt', 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
