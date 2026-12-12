"""Checks the netlist that is actually routed (the pad table) against the sources:
 A. the schematic in FIG. 5 of US 2009/0243535 A1,
 B. the terminal descriptions in the Krueger FCRB manual,
then works out, switch by switch, which motor leads are live for each way the board can be set up.
The second part documents the behaviour of the ORIGINAL circuit, including the cases where it does
something undesirable. Nothing is corrected here."""
import itertools
from design import *

pin = {(p['ref'], p['pin']): netname(p) for p in PADS}
lines = []
out = lines.append
fails = 0


def same(what, *pads):
    global fails
    nets = {pin[p] for p in pads}
    ok = len(nets) == 1 and not next(iter(nets)).startswith('~')
    fails += not ok
    out(f"  {'PASS' if ok else 'FAIL'}  {what}")


def alone(what, pad):
    global fails
    ok = pin[pad].startswith('~')
    fails += not ok
    out(f"  {'PASS' if ok else 'FAIL'}  {what}")


def distinct(what, *pads):
    global fails
    nets = [pin[p] for p in pads]
    ok = len(set(nets)) == len(nets)
    fails += not ok
    out(f"  {'PASS' if ok else 'FAIL'}  {what}")


T = lambda r: [(r, '1'), (r, '2')]
out('A. Against patent application US 2009/0243535 FIG. 5')
same('neutral: P1, P14 (motor NEUT) and the 0 V end of the primary', *T('P1'), *T('P14'), ('T1', '1'))
same('115 V pair P2/P7 on the 120 V tap', *T('P2'), *T('P7'), ('T1', '3'))
same('208 V pair P3/P8 on the 208 V tap', *T('P3'), *T('P8'), ('T1', '4'))
same('230 V pair P4/P9 on the 230 V tap', *T('P4'), *T('P9'), ('T1', '5'))
same('277 V pair P5/P10 on the 277 V tap', *T('P5'), *T('P10'), ('T1', '6'))
distinct('the four taps, neutral and motor power are six separate nets', ('P1', '1'), ('P2', '1'), ('P3', '1'), ('P4', '1'), ('P5', '1'), ('P6', '1'))
same('motor power P6 on the common contact of all three relays', *T('P6'), ('RL1', 'COM'), ('RL2', 'COM'), ('RL3', 'COM'))
same('RL1 contact to P13 HIGH', ('RL1', 'NO'), *T('P13'))
same('RL2 contact to P12 MED', ('RL2', 'NO'), *T('P12'))
same('RL3 contact to P11 LOW', ('RL3', 'NO'), *T('P11'))
for r in ('RL1', 'RL2', 'RL3'): alone(f'{r} normally closed contact not used (no interlock between relays in the figure)', (r, 'NC'))
same('secondary end 1 is R: strip R and 24 VAC tab P20', ('T1', '8'), ('TS1', '3'), *T('P20'))
same('secondary end 2 is S1: strip S1 and one side of JP2', ('T1', '11'), ('TS1', '1'), ('JP2', '1'))
same('common: other side of JP2, strip C and C, P19 COM, P21 COM', ('JP2', '2'), ('TS2', '1'), ('TS2', '2'), *T('P19'), *T('P21'))
distinct('S1 and C only meet through JP2; R is separate', ('TS1', '1'), ('TS2', '1'), ('TS1', '3'))
same('W1 to P22 HEAT', ('TS3', '1'), *T('P22'))
for ref, pn, nm in (('TS1', '2', 'S2'), ('TS2', '3', 'Y1'), ('TS3', '2', 'Y2')): alone(f'{nm} is a convenience terminal with no copper', (ref, pn))
for nm, ts, tab in (('H', ('TS4', '1'), 'P17'), ('M', ('TS4', '2'), 'P16'), ('L', ('TS4', '3'), 'P15')):
    same(f'strip {nm} in parallel with tab {tab}', ts, *T(tab))
CH = {1: ('H', 'RL1', 1), 2: ('M', 'RL2', 5), 3: ('L', 'RL3', 9)}
for k, (sig, rl, d0) in CH.items():
    band = {c['ref']: c['band'] for c in COMPS if c['kind'] == 'diode'}
    K = lambda i: (f'D{d0+i}', '1' if band[f'D{d0+i}'] == 'l' else '2')
    A = lambda i: (f'D{d0+i}', '2' if band[f'D{d0+i}'] == 'l' else '1')
    rp = [p for p in ('1', '2') if pin[(f'R{k}', p)] == pin[K(0)]]
    ok_r = len(rp) == 1
    other = (f'R{k}', '2' if rp == ['1'] else '1')
    same(f'channel {sig}: bridge + (cathodes of D{d0}, D{d0+1}) to one end of R{k}', K(0), K(1), (f'R{k}', rp[0] if ok_r else '1'))
    same(f'channel {sig}: other end of R{k}, C{k} + and one coil pin of {rl}', other, (f'C{k}', '+'), (rl, 'A2'))
    same(f'channel {sig}: bridge - (anodes of D{d0+2}, D{d0+3}), C{k} - and the other coil pin', A(2), A(3), (f'C{k}', '-'), (rl, 'A1'))
    same(f'channel {sig}: D{d0} anode and D{d0+3} cathode on common', A(0), K(3), ('TS2', '1'))
    same(f'channel {sig}: D{d0+1} anode and D{d0+2} cathode on the {sig} input', A(1), K(2), ('TS4', str(k)))
out('')
out('B. Against the Krueger FCRB manual (not in the patent figure)')
same('G and the speed-select tab P18 on one net', ('TS3', '3'), *T('P18'), ('JP3', '2'))
same('JP3 joins that net to R', ('JP3', '1'), ('TS1', '3'))
distinct('with JP3 off, G/P18 is separate from R', ('TS3', '3'), ('TS1', '3'))

# ------------------------------------------------------------------ behaviour of the original circuit
def solve(links, calls, float_closed=True, supply='P7'):
    par = {}
    def find(a):
        par.setdefault(a, a)
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    def join(a, b): par[find(a)] = find(b)
    net = lambda ref, p='1': pin[(ref, p)]
    join(net('P6'), net(supply))                       # wire jumper from the supply tab to MTR PWR
    if 'JP2' in links or float_closed: join(net('JP2', '1'), net('JP2', '2'))
    if 'JP3' in links: join(net('JP3', '1'), net('JP3', '2'))
    for a, b in links.get('wire', []): join(net(a), net(b))
    for t in calls: join('R', t)                      # thermostat or switch closing R to a terminal
    com_ok = find('S1') == find('C')
    on = {rl: com_ok and find(sig) == find('R') for sig, rl in (('H', 'RL1'), ('M', 'RL2'), ('L', 'RL3'))}
    for rl, v in on.items():
        if v: join(net(rl, 'COM'), net(rl, 'NO'))
    live = [nm for nm, n in (('HIGH', 'HI'), ('MED', 'MED'), ('LOW', 'LO')) if find(n) == find(net(supply))]
    heat = com_ok and find('W1') == find('R')
    assert find('R') != find('C'), '24 V shorted'
    assert not any(find(a) == find(b) for a in HV for b in ('R', 'C', 'S1', 'G')), 'line and 24 V bridged'
    return live, heat

JP1 = lambda to: ('P18', to)
CASES = [
 ('as shipped: JP1 on HIGH, JP2 and JP3 on', dict(JP2=1, JP3=1, wire=[JP1('P17')]), [], {}, ['HIGH'], False, ''),
 ('JP1 moved to MED', dict(JP2=1, JP3=1, wire=[JP1('P16')]), [], {}, ['MED'], False, ''),
 ('JP1 moved to LOW', dict(JP2=1, JP3=1, wire=[JP1('P15')]), [], {}, ['LOW'], False, ''),
 ('single-speed thermostat on G, JP3 off, no call', dict(JP2=1, wire=[JP1('P17')]), [], {}, [], False, ''),
 ('single-speed thermostat on G, JP3 off, G called', dict(JP2=1, wire=[JP1('P17')]), ['G'], {}, ['HIGH'], False, ''),
 ('3-speed thermostat, JP1 off, L called', dict(JP2=1, JP3=1), ['L'], {}, ['LOW'], False, ''),
 ('3-speed thermostat, JP1 off, M called', dict(JP2=1, JP3=1), ['M'], {}, ['MED'], False, ''),
 ('3-speed thermostat, JP1 off, H called', dict(JP2=1, JP3=1), ['H'], {}, ['HIGH'], False, ''),
 ('float switch in place of JP2, switch closed, H called', dict(JP3=1), ['H'], dict(float_closed=True), ['HIGH'], False, ''),
 ('float switch open (condensate high), H and W1 called', dict(JP3=1), ['H', 'W1'], dict(float_closed=False), [], False, ''),
 ('JP1 and JP3 both off, nothing wired to G or the speed tabs', dict(JP2=1), [], {}, [], False, ''),
 ('WEAK: JP1 left on HIGH and a 3-speed switch calls LOW', dict(JP2=1, JP3=1, wire=[JP1('P17')]), ['L'], {}, ['HIGH', 'LOW'], False, 'two motor taps live'),
 ('WEAK: thermostat fault calls H and M together', dict(JP2=1, JP3=1), ['H', 'M'], {}, ['HIGH', 'MED'], False, 'two motor taps live'),
 ('WEAK: all three inputs called', dict(JP2=1, JP3=1), ['H', 'M', 'L'], {}, ['HIGH', 'MED', 'LOW'], False, 'three motor taps live'),
 ('WEAK: W1 called with no fan speed called', dict(JP2=1, JP3=1), ['W1'], {}, [], True, 'heat output on, fan off'),
]
out('')
out('C. What the original circuit does (115 V supply jumpered to MTR PWR)')
out(f"  {'setup':62s} {'motor leads live':20s} heat out   result")
for name, links, calls, kw, exp_live, exp_heat, note in CASES:
    live, heat = solve(links, calls, **kw)
    ok = live == exp_live and heat == exp_heat
    fails += not ok
    out(f"  {name:62s} {'+'.join(live) or 'none':20s} {'on ' if heat else 'off'}        {'as expected' if ok else 'UNEXPECTED'}{'  <- ' + note if note else ''}")
out('')
out(f'{fails} failures')
open('out/netlist_check.txt', 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
