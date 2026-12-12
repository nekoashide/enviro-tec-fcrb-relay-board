"""Rev C netlist check. Part A: everything that must be unchanged from rev A (the original circuit).
Part B: the rev C changes. Part C: behaviour in the same setups as rev A's report, including the four
that showed a weakness there, plus the cases that matter for the relay chain."""
from design import *

pin = {(p['ref'], p['pin']): netname(p) for p in PADS}
lines = []; out = lines.append; fails = 0


def same(what, *pads):
    global fails
    nets = {pin[p] for p in pads}
    ok = len(nets) == 1 and not next(iter(nets)).startswith('~')
    fails += not ok; out(f"  {'PASS' if ok else 'FAIL'}  {what}")


def alone(what, *pads):
    global fails
    ok = all(pin[p].startswith('~') for p in pads)
    fails += not ok; out(f"  {'PASS' if ok else 'FAIL'}  {what}")


def distinct(what, *pads):
    global fails
    nets = [pin[p] for p in pads]
    ok = len(set(nets)) == len(nets)
    fails += not ok; out(f"  {'PASS' if ok else 'FAIL'}  {what}")


T = lambda r: [(r, '1'), (r, '2')]
C2 = lambda r, k: [(r, '1' + k), (r, '2' + k)]          # both pin columns of one relay contact
out('A. Unchanged from rev A (tabs, strip, jumpers, transformer)')
same('neutral: P1, P14 and the 0 V end of the primary', *T('P1'), *T('P14'), ('T1', '1'))
for a, b, t, v in (('P2', 'P7', '3', '115'), ('P3', 'P8', '4', '208'), ('P4', 'P9', '5', '230'), ('P5', 'P10', '6', '277')):
    same(f'{v} V pair {a}/{b} on its tap', *T(a), *T(b), ('T1', t))
distinct('taps, neutral and motor power are separate nets', ('P1', '1'), ('P2', '1'), ('P3', '1'), ('P4', '1'), ('P5', '1'), ('P6', '1'))
same('S1: secondary end, strip S1, JP2', ('T1', '11'), ('TS1', '1'), ('JP2', '1'))
same('common: JP2, strip C and C, P19, P21', ('JP2', '2'), ('TS2', '1'), ('TS2', '2'), *T('P19'), *T('P21'))
same('R: strip R, P20, JP3', ('TS1', '3'), *T('P20'), ('JP3', '1'))
same('G: strip G, P18, JP3', ('TS3', '3'), *T('P18'), ('JP3', '2'))
for ref, pn, nm in (('TS1', '2', 'S2'), ('TS2', '3', 'Y1'), ('TS3', '2', 'Y2')): alone(f'{nm} has no copper', (ref, pn))
for nm, ts, tab in (('H', ('TS4', '1'), 'P17'), ('M', ('TS4', '2'), 'P16'), ('L', ('TS4', '3'), 'P15')):
    same(f'strip {nm} in parallel with tab {tab}', ts, *T(tab))
band = {c['ref']: c['band'] for c in COMPS if c['kind'] == 'diode'}
K = lambda d: (d, '1' if band[d] == 'l' else '2')
A = lambda d: (d, '2' if band[d] == 'l' else '1')
for k, sig, rl, d0 in ((1, 'H', 'RL1', 1), (2, 'M', 'RL2', 5), (3, 'L', 'RL3', 9)):
    d = [f'D{d0 + i}' for i in range(4)]
    same(f'channel {sig}: bridge + to R{k}', K(d[0]), K(d[1]), (f'R{k}', '1'))
    same(f'channel {sig}: R{k}, C{k} +, coil, LED anode', (f'R{k}', '2'), (f'C{k}', '+'), (rl, 'A2'), (f'LD{k}', 'A'))
    same(f'channel {sig}: bridge -, C{k} -, coil, LED resistor', A(d[2]), A(d[3]), (f'C{k}', '-'), (rl, 'A1'), (f'R{k + 4}', '1'))
    same(f'channel {sig}: bridge AC on common', A(d[0]), K(d[3]), ('TS2', '1'))
    same(f'channel {sig}: bridge AC on the {sig} input', A(d[1]), K(d[2]), ('TS4', str(k)))
out('')
out('B. Rev C changes')
same('P6 motor power on RL1 common only', *T('P6'), *C2('RL1', '1'))
same('RL1 normally open to P13 HIGH', *C2('RL1', '4'), *T('P13'))
same('RL1 normally closed to RL2 common', *C2('RL1', '2'), *C2('RL2', '1'))
same('RL2 normally open to P12 MED', *C2('RL2', '4'), *T('P12'))
same('RL2 normally closed to RL3 common', *C2('RL2', '2'), *C2('RL3', '1'))
same('RL3 normally open to P11 LOW', *C2('RL3', '4'), *T('P11'))
alone('RL3 normally closed not used', *C2('RL3', '2'))
distinct('P6, the two chain links and the three motor leads are six separate nets', ('P6', '1'), ('RL1', '12'), ('RL2', '12'), ('P13', '1'), ('P12', '1'), ('P11', '1'))
same('W1 ends at the RL4 common', ('TS3', '1'), *C2('RL4', '1'))
same('P22 HEAT on the RL4 normally open contact', *T('P22'), *C2('RL4', '4'))
distinct('W1 and HEAT only meet through RL4', ('TS3', '1'), ('P22', '1'))
same('RL4 coil supply: cathodes of D13, D14, D15 to R4', K('D13'), K('D14'), K('D15'), ('R4', '1'))
for d, sig, n in (('D13', 'H', '1'), ('D14', 'M', '2'), ('D15', 'L', '3')): same(f'{d} anode on the {sig} input', A(d), ('TS4', n))
same('RL4 coil +: R4, C4 +, LED', ('R4', '2'), ('C4', '+'), ('RL4', 'A2'), ('LD5', 'A'))
same('RL4 coil - on common', ('RL4', 'A1'), ('C4', '-'), ('R9', '1'), ('TS2', '1'))
same('fuse F1 between the secondary and R', ('T1', '8'), ('F1', '1'))
same('R side of F1', ('F1', '2'), ('TS1', '3'))
distinct('secondary end and R only meet through F1', ('T1', '8'), ('TS1', '3'))
same('24 V indicator: R to D16 anode', A('D16'), ('TS1', '3'))
same('24 V indicator: D16 cathode to LED, resistor to common', K('D16'), ('LD4', 'A'))
same('24 V indicator returns to common', ('R8', '1'), ('TS2', '1'))


def solve(links, calls, float_closed=True, supply='P7', f1_ok=True):
    par = {}
    def find(a):
        par.setdefault(a, a)
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    def join(a, b): par[find(a)] = find(b)
    net = lambda ref, p='1': pin[(ref, p)]
    join(net('P6'), net(supply))
    if 'JP2' in links or float_closed: join(net('JP2', '1'), net('JP2', '2'))
    if 'JP3' in links: join(net('JP3', '1'), net('JP3', '2'))
    for a, b in links.get('wire', []): join(net(a), net(b))
    for t in calls: join('R', t)
    ok24 = f1_ok and find('S1') == find('C')
    on = {rl: ok24 and find(sig) == find('R') for sig, rl in (('H', 'RL1'), ('M', 'RL2'), ('L', 'RL3'))}
    on['RL4'] = ok24 and any(find(s) == find('R') for s in 'HML')
    for rl, v in on.items(): join(net(rl, '11'), net(rl, '14' if v else '12'))
    live = [nm for nm, n in (('HIGH', 'HI'), ('MED', 'MED'), ('LOW', 'LO')) if find(n) == find(net(supply))]
    heat = ok24 and find('HEAT') == find('R')
    assert find('R') != find('C')
    assert not any(find(a) == find(b) for a in HV for b in ('R', 'C', 'S1', 'G', 'W1', 'HEAT'))
    return live, heat


JP1 = lambda to: ('P18', to)
ALL = dict(JP2=1, JP3=1)
CASES = [
 ('as shipped: JP1 on HIGH, JP2 and JP3 on', dict(ALL, wire=[JP1('P17')]), [], {}, ['HIGH'], False, ''),
 ('JP1 moved to MED', dict(ALL, wire=[JP1('P16')]), [], {}, ['MED'], False, ''),
 ('JP1 moved to LOW', dict(ALL, wire=[JP1('P15')]), [], {}, ['LOW'], False, ''),
 ('single-speed thermostat on G, JP3 off, no call', dict(JP2=1, wire=[JP1('P17')]), [], {}, [], False, ''),
 ('single-speed thermostat on G, JP3 off, G called', dict(JP2=1, wire=[JP1('P17')]), ['G'], {}, ['HIGH'], False, ''),
 ('3-speed thermostat, JP1 off, L called', ALL, ['L'], {}, ['LOW'], False, ''),
 ('3-speed thermostat, JP1 off, M called', ALL, ['M'], {}, ['MED'], False, ''),
 ('3-speed thermostat, JP1 off, H called', ALL, ['H'], {}, ['HIGH'], False, ''),
 ('float switch open, H and W1 called', dict(JP3=1), ['H', 'W1'], dict(float_closed=False), [], False, ''),
 ('JP1 and JP3 both off, nothing wired', dict(JP2=1), [], {}, [], False, ''),
 ('JP1 left on HIGH and a 3-speed switch calls LOW', dict(ALL, wire=[JP1('P17')]), ['L'], {}, ['HIGH'], False, 'rev A: HIGH+LOW'),
 ('thermostat fault calls H and M together', ALL, ['H', 'M'], {}, ['HIGH'], False, 'rev A: HIGH+MED'),
 ('thermostat fault calls M and L together', ALL, ['M', 'L'], {}, ['MED'], False, ''),
 ('all three inputs called', ALL, ['H', 'M', 'L'], {}, ['HIGH'], False, 'rev A: all three'),
 ('W1 called with no fan speed called', ALL, ['W1'], {}, [], False, 'rev A: heat on with fan off'),
 ('W1 called with L called', ALL, ['W1', 'L'], {}, ['LOW'], True, ''),
 ('W1 and H called, resettable fuse tripped', ALL, ['W1', 'H'], dict(f1_ok=False), [], False, ''),
]
out('')
out('C. Behaviour (115 V supply jumpered to MTR PWR)')
out(f"  {'setup':58s} {'motor leads live':18s} heat out   result")
for name, links, calls, kw, exp_live, exp_heat, note in CASES:
    live, heat = solve(links, calls, **kw)
    ok = live == exp_live and heat == exp_heat and len(live) <= 1
    fails += not ok
    out(f"  {name:58s} {'+'.join(live) or 'none':18s} {'on ' if heat else 'off'}        {'as intended' if ok else 'WRONG'}{'   (' + note + ')' if note else ''}")
import itertools
worst = 0
for n in range(4):
    for calls in itertools.combinations('HML', n):
        for jp1 in (None, 'P17', 'P16', 'P15'):
            live, heat = solve(dict(ALL, wire=[JP1(jp1)] if jp1 else []), list(calls)); worst = max(worst, len(live))
out(f'  every combination of H, M, L calls and JP1 positions (32 cases): at most {worst} motor lead live')
fails += worst > 1
out('')
out(f'{fails} failures')
open('out/netlist_check.txt', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines[-28:]))
