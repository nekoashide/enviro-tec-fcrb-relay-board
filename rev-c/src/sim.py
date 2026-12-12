"""Rev C coil supplies. Speed relays: 24 VAC -> bridge -> 120 ohm -> 47 uF across the coil (plus LED and 10 k).
Heat relay: three diodes from H, M, L (half wave) -> 68 ohm -> 100 uF across the coil (plus LED and 10 k).
Ideal diodes with 0.7 V drop, coil as a pure resistance. Limits from the TE RT1 datasheet for the 24 VDC coil:
operate 16.8 V (11.7 mA) and release 2.4 V at 23 C, coil 1440 ohm. Rev A figures are from rev A's own report."""
import math

F = 60.0; DT = 2e-5; RCOIL = 1440.0; IOP = 16.8 / 1440.0


def steady(vac, R, C, half=False, rcoil=RCOIL):
    vp = vac * math.sqrt(2); v = 0.0; t = 0.0; acc = 0.0; n = 0; lo = 1e9; hi = 0.0; i2 = 0.0
    T = 1.2
    while t < T:
        s = vp * math.sin(2 * math.pi * F * t)
        src = (abs(s) - 1.4) if not half else (s - 0.7)
        iin = max(0.0, (src - v) / R)
        v += DT * (iin - v / rcoil - max(0.0, v - 1.9) / 10000.0) / C
        if t > T - 1 / F: acc += v; n += 1; lo = min(lo, v); hi = max(hi, v); i2 += iin * iin
        t += DT
    return acc / n, lo, hi, (i2 / n) * R


def lowest(R, C, half, rcoil):
    a, b = 12.0, 30.0
    for _ in range(16):
        m = (a + b) / 2
        if steady(m, R, C, half, rcoil)[0] / rcoil >= IOP: b = m
        else: a = m
    return b


L = []
P = L.append
for title, R, C, half in (('Speed relays RL1 to RL3 (bridge, 120 ohm, 47 uF)', 120.0, 47e-6, False),
                          ('Heat relay RL4 (half wave from H, M or L, 68 ohm, 100 uF)', 68.0, 100e-6, True)):
    P(title)
    P('   VAC   coil V   ripple V       % of 24 V   margin over the operate limit   resistor W')
    for vac in (19.0, 21.6, 24.0, 26.4, 29.0):
        m, lo, hi, pr = steady(vac, R, C, half)
        P(f'   {vac:4.1f}   {m:5.1f}    {lo:4.1f} to {hi:4.1f}   {100*m/24:4.0f} %       {100*(m/RCOIL/IOP-1):+4.0f} %                          {pr:.2f}')
    P('   coil hot (+20 % resistance):')
    for vac in (19.0, 21.6, 24.0):
        m = steady(vac, R, C, half, RCOIL * 1.2)[0]
        P(f'   {vac:4.1f}   {m:5.1f}                                {100*(m/(RCOIL*1.2)/IOP-1):+4.0f} %')
    P(f'   lowest control voltage that reaches the operate limit: {lowest(R, C, half, RCOIL):.1f} VAC cold, {lowest(R, C, half, RCOIL*1.2):.1f} VAC hot')
    P('')
P('Rev A for comparison (300 ohm, G5LE limit 18 V): 20.6 V on the coil at 24 VAC, operate limit reached at 21.1 VAC cold, 24.0 VAC hot.')
P('')
vp = 24.0 * math.sqrt(2)
vals = [max(0.0, abs(vp * math.sin(2 * math.pi * k / 2000)) - 1.4) * RCOIL / (120.0 + RCOIL) for k in range(2000)]
P(f'Speed relay with its capacitor open circuit: unsmoothed pulses, mean {sum(vals)/len(vals):.1f} V (operate limit 16.8 V).')
P('The indicator LED across the coil still lights in that state, so a relay that buzzes with its LED on points at the capacitor.')
P('')
P('Speed changes: each relay is a changeover contact and the chain runs through the normally closed sides, so two motor')
P('leads cannot be connected at once whatever the coil timing. A change to a higher speed breaks the lower lead first.')
open('out/coil_drive.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
