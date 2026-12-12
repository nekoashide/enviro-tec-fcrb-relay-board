"""Reproduction of the Johnson Controls / Enviro-Tec fan coil relay board (FCRB), PN PC-01-4000,
assembly 63-2068-0001. Rev A: the original circuit as built, nothing improved.
Circuit from FIG. 5 of US 2009/0243535 A1 (abandoned application) cross-checked against the
Krueger and Titus FCRB manuals and photos of an original board. Part positions are scaled from one
photo; the copper routing is new. Geometry in mm, origin top-left of the component side, y down."""

REV = 'A'
W, H = 152.4, 152.4
HOLES = [(11.5, 11.5), (141.0, 11.5), (11.5, 141.0), (141.0, 141.0), (56.0, 21.5), (56.0, 103.0)]
HOLE_D = 4.4            # clearance for the #8 screws the manuals call for
PINHOLES = []

TAPS = ('T120', 'T208', 'T230', 'T277')
HV = {'N', 'MP', 'HI', 'MED', 'LO'} | set(TAPS)
SWITCHED = ('MP', 'HI', 'MED', 'LO')     # the two sides of the relay contacts
HV_LAYER = {'MP': 'F'}                   # motor power runs on the component side, as on the original

PADS = []
COMPS = []


def P(ref, pin, x, y, net, drill, sx, sy=None, hv=False):
    PADS.append(dict(ref=ref, pin=str(pin), x=round(x, 3), y=round(y, 3), net=net,
                     drill=drill, sx=sx, sy=sy if sy else sx,
                     hv=bool(hv or (net in HV))))


# ---------------------------------------------------------------- relays
RELAY = 'Omron G5LE-14 DC24'


def relay_g5le(ref, yc, no_net, coil_top, coil_bot):
    """Omron G5LE, common pin on the left as fitted on the original. Common 2.0 mm outboard of the
    coil pins, contacts 12.2 mm inboard, rows 12.0 mm apart. On the original the lower contact pin
    is the one with copper on it (taken as normally open); the upper one is unused."""
    xk, xc, xn = 91.8, 93.8, 106.0
    P(ref, 'COM', xk, yc, 'MP', 1.3, 2.4)
    P(ref, 'A1', xc, yc - 6.0, coil_top, 1.3, 2.4)
    P(ref, 'A2', xc, yc + 6.0, coil_bot, 1.3, 2.4)
    P(ref, 'NC', xn, yc - 6.0, None, 1.3, 2.4, hv=True)
    P(ref, 'NO', xn, yc + 6.0, no_net, 1.3, 2.4)
    COMPS.append(dict(ref=ref, value=RELAY, kind='relay',
                      rect=(xk - 2.25, yc - 8.25, xk + 20.25, yc + 8.25), label=(101.0, yc)))


relay_g5le('RL3', 30.5, 'LO', 'BN3', 'RP3')
relay_g5le('RL2', 64.5, 'MED', 'BN2', 'RP2')
relay_g5le('RL1', 102.0, 'HI', 'BN1', 'RP1')


# ---------------------------------------------------------------- coil supplies (three identical)
def axial(ref, value, xl, xr, y, net_l, net_r, kind='res', band=None):
    P(ref, '1', xl, y, net_l, 0.9, 2.0)
    P(ref, '2', xr, y, net_r, 0.9, 2.0)
    COMPS.append(dict(ref=ref, value=value, kind=kind, axial=(xl, xr, y), band=band,
                      label=((xl + xr) / 2, y)))


def ecap(ref, value, xn, y, pitch, dia, net_n, net_p):
    P(ref, '-', xn, y, net_n, 0.8, 1.6)
    P(ref, '+', xn + pitch, y, net_p, 0.8, 1.6)
    COMPS.append(dict(ref=ref, value=value, kind='ecap', circle=(xn + pitch / 2, y, dia / 2),
                      plus=(xn + pitch, y), label=(xn - dia / 2 - 1.6, y)))


RC = '300R 0.25W 5%'
CC = '33uF 50V'          # see README: the fitted value is not confirmed
DI = '1N4004'


def channel(k, d0, xdl, ys, rx, ry, r_bp_right, cx, cy, sig):
    """One relay coil supply. Diodes d0..d0+3 top to bottom: the first two have their cathodes on the
    left pad (bridge +), the last two their anodes (bridge -). Right pads: common, signal, signal, common."""
    bp, rp, bn = f'BP{k}', f'RP{k}', f'BN{k}'
    right = ('C', sig, sig, 'C')
    for i in range(4):
        left = bp if i < 2 else bn
        axial(f'D{d0 + i}', DI, xdl, xdl + 10.0, ys[i], left, right[i], kind='diode',
              band='l' if i < 2 else 'r')
    if r_bp_right:
        axial(f'R{k}', RC, rx, rx + 12.5, ry, rp, bp)
    else:
        axial(f'R{k}', RC, rx, rx + 12.5, ry, bp, rp)
    ecap(f'C{k}', CC, cx, cy, 2.5, 6.3, bn, rp)


channel(3, 9, 104.5, (42.5, 46.0, 49.5, 53.0), 89.5, 42.5, True, 92.0, 47.0, 'L')
channel(2, 5, 103.0, (78.5, 82.0, 85.5, 89.0), 89.5, 76.0, True, 93.0, 84.5, 'M')
channel(1, 1, 90.5, (115.0, 118.5, 122.0, 125.5), 79.0, 111.0, False, 82.0, 120.0, 'H')

# ---------------------------------------------------------------- transformer
# Signal Transformer B-2167B on the original (label: 0 / 120 / 208 / 230 / 277). No public datasheet:
# pin positions are scaled from photos and must be checked against the part actually fitted.
XP, XS = 38.5, 70.5
PRI = {1: ('N', 40.0), 2: (None, 45.0), 3: ('T120', 52.5), 4: ('T208', 60.0), 5: ('T230', 67.5),
       6: ('T277', 75.0)}
for k, (net, y) in PRI.items():
    P('T1', k, XP, y, net, 1.3, 2.6, hv=True)
SEC = {7: (None, 76.5), 8: ('R', 69.0), 9: (None, 61.5), 10: (None, 54.0), 11: ('S1', 46.5),
       12: (None, 39.0)}
for k, (net, y) in SEC.items():
    P('T1', k, XS, y, net, 1.3, 2.6)
COMPS.append(dict(ref='T1', value='Transformer 25 VA, 0-120-208-230-277 V to 24 V, PCB pins', kind='xfmr',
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
for ref, y, net, text in (('P22', 26.0, 'W1', 'HEAT'), ('P21', 36.0, 'C', 'COM'), ('P18', 51.5, 'G', 'R'),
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
    return 1.0 if n in ('R', 'S1', 'C', 'G') else 0.8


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
