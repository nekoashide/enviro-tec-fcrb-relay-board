"""Fan coil relay board, rev C: the rev A circuit (original PC-01-4000) reworked against the weak points in
WEAKNESSES.md. Same outline, mounting holes, tabs, thermostat strip and jumpers as rev A, so it wires the same way.
Changes: speed relays chained through their normally closed contacts (only one motor lead can be live, highest
speed wins), 16 A relays with a 400 VAC switching limit, coil supplies re-valued for full coil voltage,
a fourth relay that passes the heat call only while a fan speed is called, a resettable fuse in the 24 V
secondary, indicator LEDs. Geometry in mm, origin top-left of the component side, y down."""

REV = 'C'
W, H = 152.4, 152.4
HOLES = [(11.5, 11.5), (141.0, 11.5), (11.5, 141.0), (141.0, 141.0), (56.0, 21.5), (56.0, 103.0)]
HOLE_D = 4.4
PINHOLES = []

TAPS = ('T120', 'T208', 'T230', 'T277')
HV = {'N', 'MP', 'N12', 'N23', 'HI', 'MED', 'LO'} | set(TAPS)
SWITCHED = ('MP', 'N12', 'N23', 'HI', 'MED', 'LO')     # the motor path through the relay chain
HV_LAYER = {'MP': 'F'}

PADS = []
COMPS = []


def P(ref, pin, x, y, net, drill, sx, sy=None, hv=False):
    PADS.append(dict(ref=ref, pin=str(pin), x=round(x, 3), y=round(y, 3), net=net,
                     drill=drill, sx=sx, sy=sy if sy else sx,
                     hv=bool(hv or (net in HV))))


# ---------------------------------------------------------------- relays (four of one type)
RELAY = 'TE Schrack RTD14024'
RD, RP_ = 1.4, 2.4
# Pad pattern of the TE RT series (drawing S0418-CA, read for rev B of the Carrier board): coil pins at one end,
# contact rows 15.26 / 20.3 / 25.34 mm away (NC, COM, NO), two pin columns 7.5 mm apart. The 16 A single-pole
# RT1 has two pins per contact; the board joins both columns, so a two-pole RT2 also fits with its poles in parallel.


def relay_v(ref, xa, y0, com, nc, no, coil_l, coil_r, hv=True):
    """relay standing with the coil end up and the contacts toward the motor tabs"""
    P(ref, 'A2', xa, y0, coil_l, RD, RP_)
    P(ref, 'A1', xa + 7.5, y0, coil_r, RD, RP_)
    for name, dy, net in (('2', 15.26, nc), ('1', 20.3, com), ('4', 25.34, no)):
        P(ref, '1' + name, xa, y0 + dy, net, RD, RP_, hv=hv)
        P(ref, '2' + name, xa + 7.5, y0 + dy, net, RD, RP_, hv=hv)
    COMPS.append(dict(ref=ref, value=RELAY, kind='relay', rect=(xa - 2.6, y0 - 2.35, xa + 10.1, y0 + 26.65),
                      label=(xa + 3.75, y0 + 7.6)))


def relay_h(ref, x0, yt, com, nc, no, coil_t, coil_b, hv=False):
    P(ref, 'A2', x0, yt, coil_t, RD, RP_)
    P(ref, 'A1', x0, yt + 7.5, coil_b, RD, RP_)
    for name, dx, net in (('2', 15.26, nc), ('1', 20.3, com), ('4', 25.34, no)):
        P(ref, '2' + name, x0 + dx, yt, net, RD, RP_, hv=hv)
        P(ref, '1' + name, x0 + dx, yt + 7.5, net, RD, RP_, hv=hv)
    COMPS.append(dict(ref=ref, value=RELAY, kind='relay', rect=(x0 - 2.35, yt - 2.6, x0 + 26.65, yt + 10.1),
                      label=(x0 + 7.6, yt + 3.75)))


def axial(ref, value, xl, xr, y, net_l, net_r, kind='res', band=None):
    P(ref, '1', xl, y, net_l, 0.9, 2.0)
    P(ref, '2', xr, y, net_r, 0.9, 2.0)
    COMPS.append(dict(ref=ref, value=value, kind=kind, axial=(xl, xr, y), band=band,
                      label=((xl + xr) / 2, y)))


def ecap(ref, value, xp, y, dia, net_p, net_n):
    """radial electrolytic, 3.5 mm pitch, + on the left"""
    P(ref, '+', xp, y, net_p, 0.9, 1.9)
    P(ref, '-', xp + 3.5, y, net_n, 0.9, 1.9)
    COMPS.append(dict(ref=ref, value=value, kind='ecap', circle=(xp + 1.75, y, dia / 2), plus=(xp, y)))


def led_unit(led, res, value, x, y0, ret, pnet, colour, text):
    """stand-up resistor (5 mm) above a 3 mm LED on one vertical line: pnet -> LED -> resistor -> ret"""
    node = led + 'K'
    P(res, '1', x, y0, ret, 0.9, 2.0)
    P(res, '2', x, y0 + 5.0, node, 0.9, 2.0)
    P(led, 'K', x, y0 + 7.5, node, 0.9, 1.8)
    P(led, 'A', x, y0 + 10.04, pnet, 0.9, 1.8)
    COMPS.append(dict(ref=res, value=value, kind='resv', line=(x, y0, x, y0 + 5.0)))
    COMPS.append(dict(ref=led, value=f'LED {colour} 3 mm 2 mA', kind='led', circle=(x, y0 + 8.77, 1.9), text=text))


RC = '120R 0.6W 1%'
CC = '47uF 63V 105C'
DI = '1N4004'
# Speed relays, staggered by one contact row so each normally closed row lines up with the next relay's common row.
# Chain: P6 -> RL1 common; RL1 NO -> HIGH; RL1 NC -> RL2 common; RL2 NO -> MED; RL2 NC -> RL3 common; RL3 NO -> LOW.
SPEED = [(1, 'RL1', 95.5, 96.0, 'MP', 'N12', 'HI', 'H', 1, 'HIGH'),
         (2, 'RL2', 109.0, 90.96, 'N12', 'N23', 'MED', 'M', 5, 'MED'),
         (3, 'RL3', 122.5, 85.92, 'N23', None, 'LO', 'L', 9, 'LOW')]
for k, ref, xa, y0, com, nc, no, sig, d0, text in SPEED:
    bp, rp, bn = f'BP{k}', f'RP{k}', f'BN{k}'
    relay_v(ref, xa, y0, com, nc, no, rp, bn)
    base = round(y0 * 2) / 2
    right = ('C', sig, sig, 'C')
    for i in range(4):          # bridge: first two cathodes left (+), last two anodes left (-)
        axial(f'D{d0 + i}', DI, xa, xa + 10.0, base - 34.0 + 3.5 * i, bp if i < 2 else bn, right[i], kind='diode',
              band='l' if i < 2 else 'r')
    axial(f'R{k}', RC, xa, xa + 10.0, base - 19.5, bp, rp)
    ecap(f'C{k}', CC, xa + 5.5, base - 12.0, 8.0, rp, bn)
    led_unit(f'LD{k}', f'R{k + 4}', '10k 0.25W', xa, base - 16.5, bn, rp, 'red', text)

# Heat relay: W1 reaches the HEAT tab only through RL4, and RL4 is fed from the three speed inputs.
relay_h('RL4', 96.0, 26.0, 'W1', None, 'HEAT', 'RP4', 'C')
for i, sig in enumerate(('H', 'M', 'L')):
    axial(f'D{13 + i}', DI, 98.0, 108.0, 40.0 + 3.5 * i, sig, 'AP', kind='diode', band='r')
axial('R4', '68R 0.6W 1%', 111.5, 121.5, 40.0, 'AP', 'RP4')
ecap('C4', '100uF 63V 105C', 113.0, 46.5, 8.0, 'RP4', 'C')
led_unit('LD5', 'R9', '10k 0.25W', 124.0, 38.5, 'C', 'RP4', 'yellow', 'HEAT OK')

# Resettable fuse in the 24 V secondary and a 24 V indicator after it (and after JP2 / the float switch).
P('F1', '1', 86.0, 28.0, 'RT', 1.0, 2.2)
P('F1', '2', 86.0, 33.1, 'R', 1.0, 2.2)
COMPS.append(dict(ref='F1', value='PTC resettable fuse 1.35 A hold, 60 V or more, radial 5.1 mm', kind='box',
                  rect=(83.7, 25.4, 88.3, 35.7), label=(89.6, 30.55), rot=90, text='F1 PTC'))
axial('D16', DI, 84.5, 94.5, 40.5, 'R', 'PWA', kind='diode', band='r')
led_unit('LD4', 'R8', '4k7 0.25W', 86.0, 44.0, 'C', 'PWA', 'green', '24V')

# ---------------------------------------------------------------- transformer
# Same estimated footprint as rev A. The successor board's Hartland 02-256-2243 (30 VA, pins 1/3/4/5/6 and 8-11,
# internal thermal protection) uses the same pin numbering; positions must still be checked against the part.
XP, XS = 38.5, 70.5
PRI = {1: ('N', 40.0), 2: (None, 45.0), 3: ('T120', 52.5), 4: ('T208', 60.0), 5: ('T230', 67.5),
       6: ('T277', 75.0)}
for k, (net, y) in PRI.items():
    P('T1', k, XP, y, net, 1.3, 2.6, hv=True)
SEC = {7: (None, 76.5), 8: ('RT', 69.0), 9: (None, 61.5), 10: (None, 54.0), 11: ('S1', 46.5),
       12: (None, 39.0)}
for k, (net, y) in SEC.items():
    P('T1', k, XS, y, net, 1.3, 2.6)
COMPS.append(dict(ref='T1', value='Transformer 30 VA class 2 with thermal protection, 0-120-208-240-277 V to 24 V, PCB pins', kind='xfmr',
                  rect=(27.5, 25.5, 81.5, 89.5), label=(54.5, 30.5)))


# ---------------------------------------------------------------- quick-connect tabs (0.250 in)
TAB = 'PCB quick-connect tab 6.35 x 0.81 mm, two legs on 5.08 mm'


def tab_h(ref, x, y, net, text, side):
    P(ref, '1', x, y, net, 1.5, 2.8)
    P(ref, '2', x + 5.08, y, net, 1.5, 2.8)
    COMPS.append(dict(ref=ref, value=TAB, kind='tab', rect=(x - 1.9, y - 1.9, x + 6.98, y + 1.9),
                      text=text, side=side, at=(x, y)))


def tab_v(ref, x, y, net, text):
    P(ref, '1', x, y, net, 1.5, 2.8)
    P(ref, '2', x, y + 5.08, net, 1.5, 2.8)
    COMPS.append(dict(ref=ref, value=TAB, kind='tab', rect=(x - 1.9, y - 1.9, x + 1.9, y + 6.98),
                      text=text, side='v', at=(x, y)))


for ref, y, net, text in (('P1', 29.5, 'N', 'L2/NEUT'), ('P2', 45.0, 'T120', '115'), ('P7', 53.5, 'T120', '115'),
                          ('P3', 69.5, 'T208', '208'), ('P8', 78.5, 'T208', '208'),
                          ('P4', 94.0, 'T230', '230'), ('P9', 103.0, 'T230', '230'),
                          ('P5', 119.0, 'T277', '277'), ('P10', 128.0, 'T277', '277')):
    tab_h(ref, 11.0, y, net, text, 'L')
for ref, y, net, text in (('P22', 26.0, 'HEAT', 'HEAT'), ('P21', 36.0, 'C', 'COM'), ('P18', 51.5, 'G', 'R'),
                          ('P15', 64.0, 'L', 'LOW'), ('P16', 77.0, 'M', 'MED'), ('P17', 89.5, 'H', 'HIGH'),
                          ('P20', 107.5, 'R', 'R'), ('P19', 118.0, 'C', 'COM')):
    tab_h(ref, 137.0, y, net, text, 'R')
for ref, x, net, text in (('P6', 70.5, 'MP', 'MTR PWR'), ('P14', 96.5, 'N', 'NEUT'), ('P13', 106.5, 'HI', 'HIGH'),
                          ('P12', 117.0, 'MED', 'MED'), ('P11', 127.5, 'LO', 'LOW')):
    tab_v(ref, x, 136.5, net, text)

# ---------------------------------------------------------------- thermostat terminals and jumpers
TS = [('TS1', 50.5, ('S1', None, 'R'), ('S1', 'S2', 'R')), ('TS2', 69.0, ('C', 'C', None), ('C', 'C', 'Y1')),
      ('TS3', 87.5, ('W1', None, 'G'), ('W1', 'Y2', 'G')), ('TS4', 106.0, ('H', 'M', 'L'), ('H', 'M', 'L'))]
for ref, x0, nets, names in TS:
    for i, net in enumerate(nets):
        P(ref, i + 1, x0 + 5.08 * i, 8.0, net, 1.3, 2.6)
    COMPS.append(dict(ref=ref, value='Terminal block 3-pole 5.08 mm, screw', kind='conn',
                      rect=(x0 - 2.8, 3.2, x0 + 12.96, 12.6), label=(x0 + 5.08, 14.3), names=names, x0=x0))
JP = 'Header 2-pin 2.54 mm with shunt'
P('JP2', '1', 37.0, 14.5, 'S1', 1.0, 1.7)
P('JP2', '2', 39.54, 14.5, 'C', 1.0, 1.7)
COMPS.append(dict(ref='JP2', value=JP, kind='jumper', rect=(35.6, 13.1, 40.94, 15.9), label=(38.27, 17.6)))
P('JP3', '1', 69.0, 20.5, 'R', 1.0, 1.7)
P('JP3', '2', 71.54, 20.5, 'G', 1.0, 1.7)
COMPS.append(dict(ref='JP3', value=JP, kind='jumper', rect=(67.6, 19.1, 72.94, 21.9), label=(76.4, 20.5)))


def netname(p):
    return p['net'] or f"~{p['ref']}.{p['pin']}"


NC_HV = {netname(p) for p in PADS if p['net'] is None and p['hv']}


def is_hv(n):
    return n in HV or n in NC_HV


def switched(n):
    return n in SWITCHED or (n in NC_HV and n.startswith('~RL'))


def clr(a, b):
    """copper-to-copper clearance rule between two nets, mm"""
    if a == b:
        return 0.0
    ha, hb = is_hv(a), is_hv(b)
    if ha and hb:
        if switched(a) and switched(b):
            return 1.5          # across an open relay contact
        if a == '~T1.2' or b == '~T1.2':
            return 1.5          # unused transformer pin between the 0 V and 120 V pins
        return 3.2
    if ha != hb:
        return 3.2
    return 0.5


def width(n):
    if n in HV:
        return 2.0
    return 1.0 if n in ('R', 'RT', 'S1', 'C', 'G', 'W1', 'HEAT') else 0.8


VIA_D, VIA_DRILL = 1.3, 0.6
EDGE_CLR = 1.0
HOLE_KEEP = HOLE_D / 2 + 1.5
PIN_KEEP = 3.0
# no copper on the component side under the transformer body (its steel core sits on the board)
TOP_KEEPOUT = [(27.0, 25.0, 82.0, 90.0)]
PREROUTE = {}
PRESEED = {}

NETS = {}
for p in PADS:
    if p['net']:
        NETS.setdefault(p['net'], []).append(p)

if __name__ == '__main__':
    print(len(PADS), 'pads', len(NETS), 'nets', len(COMPS), 'components')
    for n, ps in sorted(NETS.items()):
        print(f"{n:6s}", ' '.join(f"{p['ref']}.{p['pin']}" for p in ps))
    print('single-pad nets:', [n for n, ps in NETS.items() if len(ps) < 2])
    print('unconnected pads:', [netname(p) for p in PADS if p['net'] is None])
