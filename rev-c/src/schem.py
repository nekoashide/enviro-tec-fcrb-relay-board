import math
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, FancyBboxPatch, Arc

K = '#1a1a1a'; D = '#0b5cad'; M = '#b3261e'; G = '#6b6b6b'; A = '#a35a00'
fig, ax = plt.subplots(figsize=(17, 13.6), dpi=150)
LW = 1.1


def wire(*pts, c=K, ls='-', lw=LW):
    ax.plot([p[0] for p in pts], [p[1] for p in pts], c=c, lw=lw, ls=ls, solid_capstyle='round', zorder=2)


def dot(x, y, c=K): ax.add_patch(Circle((x, y), 0.38, fc=c, ec=c, zorder=4))


def tab(x, y, ref, label, c=K, side='l'):
    """quick-connect tab: pointed box with the reference and the silkscreen name"""
    w = 7.0
    ax.add_patch(FancyBboxPatch((x - w / 2, y - 1.15), w, 2.3, boxstyle='round,pad=0.03,rounding_size=0.45', fc='#fff', ec=c, lw=1.2, zorder=5))
    ax.text(x, y, ref, ha='center', va='center', fontsize=7.6, color=c, zorder=6, fontweight='bold')
    if side == 'l': ax.text(x - w / 2 - 0.6, y, label, ha='right', va='center', fontsize=7.4, color=c)
    elif side == 'r': ax.text(x + w / 2 + 0.6, y, label, ha='left', va='center', fontsize=7.4, color=c)
    elif side == 'b': ax.text(x, y + 1.8, label, ha='center', va='top', fontsize=7.4, color=c)
    else: ax.text(x, y - 1.7, label, ha='center', va='bottom', fontsize=7.4, color=c)


def screw(x, y, name, c=K, side='t'):
    """thermostat strip terminal"""
    ax.add_patch(Circle((x, y), 1.05, fc='#eaf5ea', ec=c, lw=1.2, zorder=5))
    ax.plot([x - 0.7, x + 0.7], [y + 0.7, y - 0.7], c=c, lw=1.0, zorder=6)
    if side == 't': ax.text(x, y - 1.6, name, ha='center', va='bottom', fontsize=8, color=c, fontweight='bold')
    elif side == 'b': ax.text(x, y + 1.6, name, ha='center', va='top', fontsize=8, color=c, fontweight='bold')
    else: ax.text(x + 1.6, y, name, ha='left', va='center', fontsize=8, color=c, fontweight='bold')


def diode(x, y, ref, left=True):
    s = -1 if left else 1          # arrow points left (cathode on the left) or right
    ax.add_patch(Polygon([(x - s * 0.95, y - 0.85), (x - s * 0.95, y + 0.85), (x + s * 0.85, y)], fc=K, ec=K, zorder=4))
    ax.plot([x + s * 0.85, x + s * 0.85], [y - 0.85, y + 0.85], c=K, lw=1.6, zorder=4)
    ax.text(x, y - 1.05, ref, ha='center', va='bottom', fontsize=6.6, color=K)


def res(x, y, ref, val):
    ax.add_patch(Rectangle((x - 2.3, y - 0.8), 4.6, 1.6, fc='white', ec=K, lw=1.1, zorder=4))
    ax.text(x, y - 1.25, ref, ha='center', va='bottom', fontsize=7.2, color=K)
    ax.text(x, y, val, ha='center', va='center', fontsize=6.8, color=D, zorder=5, fontweight='bold')


def winding(x, y0, y1, n, side, c=K):
    h = (y1 - y0) / n
    for i in range(n):
        ax.add_patch(Arc((x, y0 + h * (i + 0.5)), h * 0.9, h, theta1=90 if side < 0 else -90, theta2=270 if side < 0 else 90, ec=c, lw=1.3, zorder=3))


def jumper(x, y, ref, c=K):
    for dx in (-1.6, 1.6): ax.add_patch(Circle((x + dx, y), 0.5, fc='white', ec=c, lw=1.1, zorder=5))
    ax.add_patch(FancyBboxPatch((x - 2.3, y - 0.95), 4.6, 1.9, boxstyle='round,pad=0.02,rounding_size=0.6', fc='none', ec=c, lw=0.9, ls=(0, (3, 2)), zorder=4))
    ax.text(x, y - 1.5, ref, ha='center', va='bottom', fontsize=7.6, color=c, fontweight='bold')



NEW = '#1b7a3a'


def led(x, y0, y1, ref, rref, rval, c=K):
    """LED and series resistor between two horizontal wires at y0 (+) and y1 (-)"""
    dot(x, y0, c); dot(x, y1, c); wire((x, y0), (x, y1), c=c)
    ym = (y0 + y1) / 2
    ax.add_patch(Rectangle((x - 0.7, y0 + 0.5), 1.4, ym - y0 - 1.1, fc='white', ec=c, lw=1.0, zorder=4))
    ax.add_patch(Polygon([(x - 0.8, ym + 0.2), (x + 0.8, ym + 0.2), (x, ym + 1.5)], fc=c, ec=c, zorder=4))
    ax.plot([x - 0.8, x + 0.8], [ym + 1.5, ym + 1.5], c=c, lw=1.4, zorder=4)
    ax.text(x - 1.1, y0 + 1.3, f'{rref} {rval}', ha='right', va='center', fontsize=6.2, color=c)
    ax.text(x - 1.1, ym + 0.9, ref, ha='right', va='center', fontsize=6.6, color=c)


def flag(x, y, name, c=K, side='l'):
    w = 1.6 + 0.9 * len(name)
    x0 = x - w if side == 'l' else x
    ax.add_patch(FancyBboxPatch((x0, y - 0.95), w, 1.9, boxstyle='round,pad=0.02,rounding_size=0.9', fc='#f0f0f0', ec=c, lw=0.9, zorder=5))
    ax.text(x0 + w / 2, y, name, ha='center', va='center', fontsize=7.4, color=c, fontweight='bold', zorder=6)


# ================================================================= line voltage (left, red)
XT = 9.0; XP = 30.0; XS = 35.5
TAPY = {'0': 12.0, '120': 22.0, '208': 32.0, '230': 42.0, '277': 52.0}
ax.text(1.5, 3.0, 'Line voltage', fontsize=12, fontweight='bold', color=M)
tab(XT, 12.0, 'P1', 'L2/NEUT', M, 't'); tab(XT, 16.0, 'P14', 'NEUT to fan motor', M, 'b')
wire((XT + 3.5, 12.0), (XP, 12.0), c=M); wire((XT + 3.5, 16.0), (16.5, 16.0), (16.5, 12.0), c=M); dot(16.5, 12.0, M)
for v, (a, b) in (('120', ('P2', 'P7')), ('208', ('P3', 'P8')), ('230', ('P4', 'P9')), ('277', ('P5', 'P10'))):
    y = TAPY[v]
    tab(XT, y - 1.6, a, '115' if v == '120' else v, M, 'l'); tab(XT, y + 1.6, b, '', M, 'l')
    wire((XT + 3.5, y - 1.6), (16.5, y - 1.6), (16.5, y + 1.6), (XT + 3.5, y + 1.6), c=M); dot(16.5, y, M)
    wire((16.5, y), (XP, y), c=M)
    ax.text(XP - 0.8, y - 0.5, v + ' V', ha='right', va='bottom', fontsize=7, color=M)
ax.text(XP - 0.8, 11.5, '0 V', ha='right', va='bottom', fontsize=7, color=M)
winding(XP, 12.0, 52.0, 16, -1, M)
for dx in (2.2, 2.9, 3.6): wire((XP + dx, 14.0), (XP + dx, 50.0), c=G, lw=1.0)
winding(XS + 0.6, 24.0, 40.0, 7, 1, K)
ax.text(XP + 2.9, 56.0, 'T1  30 VA', ha='center', va='top', fontsize=8.5, fontweight='bold', color=NEW)
ax.text(XP + 2.9, 58.3, 'with internal thermal protection', ha='center', va='top', fontsize=6.8, color=NEW)
ax.add_patch(Rectangle((XP - 6.5, 9.0), 14.6, 46.0, fc='none', ec=G, lw=0.8, ls=(0, (4, 3))))
YB = 72.0
tab(XT, YB, 'P6', 'MTR PWR', M, 't')
wire((XT - 3.5, 23.6), (2.0, 23.6), (2.0, YB), (XT - 3.5, YB), c=A, ls=(0, (5, 3)), lw=1.3)
ax.text(1.2, 63.0, 'wire jumper from the tab that matches\nthe supply (115 V shown) to P6', fontsize=7, color=A, va='center', ha='left', bbox=dict(fc='white', ec='none', pad=1.5))
# relay chain
xs = [(50.0, 'RL1', 'P13', 'HIGH'), (67.0, 'RL2', 'P12', 'MED'), (84.0, 'RL3', 'P11', 'LOW')]
wire((XT + 3.5, YB), (xs[0][0], YB), c=M)
for i, (x, rl, tb, nm) in enumerate(xs):
    for cx, cy in ((x, YB), (x + 6.0, YB), (x + 3.0, YB + 4.2)): ax.add_patch(Circle((cx, cy), 0.45, fc='white', ec=M, lw=1.1, zorder=5))
    wire((x + 0.4, YB - 0.2), (x + 5.6, YB - 1.3), c=M, lw=1.5)          # arm resting on the normally closed side
    ax.text(x + 3.0, YB - 2.0, rl, ha='center', va='bottom', fontsize=7.6, color=M, fontweight='bold')
    ax.text(x + 6.6, YB + 1.2, 'NC', fontsize=6.4, color=M, va='top'); ax.text(x + 3.9, YB + 4.2, 'NO', fontsize=6.4, color=M, va='center')
    wire((x + 3.0, YB + 4.65), (x + 3.0, YB + 9.0), c=M); tab(x + 3.0, YB + 10.2, tb, nm + ' to fan motor', M, 'b')
    if i < 2: wire((x + 6.45, YB), (xs[i + 1][0] - 0.45, YB), c=M)
    else: wire((x + 6.45, YB), (x + 9.5, YB), c=M); ax.text(x + 10.0, YB, 'not used', fontsize=6.6, color=M, va='center')
ax.text(9.0, YB + 7.0, 'Rev C: the feed to each lower speed passes through the\nnormally closed contact of the speed\nabove it. A relay that pulls in cuts off\neverything below it, so only one motor lead\ncan be live and the highest speed wins.', fontsize=7.4, color=NEW, va='center')

# ================================================================= 24 V (right, black)
ax.text(42.0, 11.6, '24 VAC control', fontsize=12, fontweight='bold')
YR = 8.0; YC = 62.0; XCR = 96.0
wire((XS + 0.6, 24.0), (40.0, 24.0), (40.0, YR), (70.5, YR))
ax.add_patch(Rectangle((38.9, 14.0), 2.2, 6.0, fc='#eafaef', ec=NEW, lw=1.3, zorder=4))
ax.text(41.7, 17.0, 'F1 resettable\nfuse 1.35 A', fontsize=6.8, color=NEW, va='center')
ax.text(41.0, 23.4, 'R', fontsize=8.5, fontweight='bold', va='bottom')
screw(48.0, YR - 2.6, 'R'); wire((48.0, YR - 1.55), (48.0, YR)); dot(48.0, YR)
tab(58.5, YR - 2.9, 'P20', '24 VAC  R', K, 't'); wire((58.5, YR - 1.75), (58.5, YR)); dot(58.5, YR)
jumper(72.6, YR, 'JP3'); wire((74.7, YR), (118.0, YR))
ax.text(72.6, YR + 1.5, 'joins G to R', ha='center', va='top', fontsize=6.6, color=G)
screw(82.0, YR - 2.6, 'G'); wire((82.0, YR - 1.55), (82.0, YR)); dot(82.0, YR)
tab(118.0 + 3.5, YR, 'P18', 'SPEED SELECT  R', K, 't')
for i, nmm in enumerate(('S2', 'Y1', 'Y2')): screw(98.0 + 4.6 * i, 3.6, nmm, c=G, side='b')
ax.text(110.6, 3.6, 'no copper', fontsize=6.8, color=G, va='center')
wire((XS + 0.6, 40.0), (40.0, 40.0), (40.0, YC), (50.9, YC))
ax.text(41.0, 40.6, 'S1', fontsize=8.5, fontweight='bold', va='top')
screw(45.5, YC + 2.6, 'S1', side='b'); wire((45.5, YC + 1.55), (45.5, YC)); dot(45.5, YC)
jumper(53.0, YC, 'JP2'); wire((55.1, YC), (126.0, YC))
ax.text(53.0, YC + 1.5, 'float switch goes here\n(S1 to C) with JP2 off', ha='center', va='top', fontsize=6.6, color=G)
for x in (62.0, 67.0): screw(x, YC + 2.6, 'C', side='b'); wire((x, YC + 1.55), (x, YC)); dot(x, YC)
ax.text(57.6, YC - 0.5, 'C', fontsize=8.5, fontweight='bold', va='bottom')
tab(110.0, YC + 3.0, 'P19', '24 VAC  COM', K, 'b'); wire((110.0, YC + 1.85), (110.0, YC)); dot(110.0, YC)
tab(126.0, YC + 3.0, 'P21', 'EH RELAY COIL  COM', K, 'b'); wire((126.0, YC + 1.85), (126.0, YC))
wire((XCR, YC), (XCR, 15.0)); dot(XCR, YC)
CH = [(15.0, 'RL1', 1, 1, 'H', 'P17', 'HIGH'), (30.0, 'RL2', 2, 5, 'M', 'P16', 'MED'), (45.0, 'RL3', 3, 9, 'L', 'P15', 'LOW')]
XL, XD, XRN, XSIG = 82.0, 86.0, 90.0, 93.0
for (y, rl, k, d0, sig, tb, nm) in CH:
    ys = [y, y + 3.0, y + 6.0, y + 9.0]
    for i, yy in enumerate(ys):
        wire((XL, yy), (XRN, yy)); diode(XD, yy, f'D{d0 + i}', left=(i < 2))
    wire((XL, ys[0]), (XL, ys[1])); wire((XL, ys[2]), (XL, ys[3]))
    yp, yn = ys[0] + 1.5, ys[2] + 1.5
    dot(XL, yp); dot(XL, yn)
    wire((XRN, ys[0]), (XCR, ys[0])); wire((XRN, ys[3]), (XCR, ys[3])); dot(XCR, ys[3])
    if y > 15.0: dot(XCR, ys[0])
    wire((XRN, ys[1]), (XSIG, ys[1]), (XSIG, ys[2]), (XRN, ys[2])); ysig = ys[1] + 1.5
    dot(XSIG, ysig); wire((XSIG, ysig), (XCR - 0.9, ysig)); ax.add_patch(Arc((XCR, ysig), 1.8, 1.8, theta1=180, theta2=360, ec=K, lw=LW, zorder=3)); wire((XCR + 0.9, ysig), (112.0, ysig))
    tab(104.5, ysig, tb, '', K, 't'); ax.text(104.5, ysig - 1.7, nm, ha='center', va='bottom', fontsize=7.2)
    screw(113.1, ysig, sig, side='r')
    wire((XL, yp), (53.0, yp)); res(75.0, yp, f'R{k}', '120 Ω'); wire((XL, yn), (53.0, yn))
    dot(67.0, yp); dot(67.0, yn); wire((67.0, yp), (67.0, yp + 1.35))
    ax.plot([65.9, 68.1], [yp + 1.35, yp + 1.35], c=K, lw=1.6, zorder=4); ax.plot([65.9, 68.1], [yp + 2.05, yp + 2.05], c=K, lw=1.6, zorder=4)
    wire((67.0, yp + 2.05), (67.0, yn))
    ax.text(68.6, yp + 1.0, '+', fontsize=8, va='center'); ax.text(65.4, yp + 1.7, f'C{k}', ha='right', va='center', fontsize=7.2)
    ax.text(68.6, yp + 2.75, '47 µF', ha='left', va='center', fontsize=6.8, color=D, fontweight='bold')
    dot(60.0, yp); dot(60.0, yn); wire((60.0, yp), (60.0, yp + 0.6)); wire((60.0, yn), (60.0, yn - 0.6))
    ax.add_patch(Rectangle((58.3, yp + 0.6), 3.4, yn - yp - 1.2, fc='#fff7e0', ec=K, lw=1.3, zorder=4))
    ax.text(60.0, (yp + yn) / 2, rl, ha='center', va='center', fontsize=7.6, fontweight='bold', zorder=5, rotation=90)
    led(53.0, yp, yn, f'LD{k}', f'R{k + 4}', '10k', c=NEW)
wire((121.5, YR + 1.15), (121.5, 13.2), (108.0, 13.2), (108.0, 18.0), (107.0, 19.5), c=A, ls=(0, (5, 3)), lw=1.3)
ax.text(122.4, 12.0, 'JP1: loose wire jumper, P18 to one speed tab.\nShipped on HIGH. Take it off when a 3-speed\nswitch or thermostat drives H, M, L.', fontsize=7, color=A, va='top')
# heat path through RL4
screw(118.0, 54.5, 'W1', side='b'); wire((119.05, 54.5), (123.0, 54.5))
for cx in (123.4, 128.6): ax.add_patch(Circle((cx, 54.5), 0.45, fc='white', ec=NEW, lw=1.1, zorder=5))
wire((123.8, 54.3), (128.0, 52.6), c=NEW, lw=1.5); wire((129.05, 54.5), (131.5, 54.5))
ax.text(126.0, 51.8, 'RL4 NO', ha='center', va='bottom', fontsize=7, color=NEW, fontweight='bold')
tab(135.0, 54.5, 'P22', 'EH RELAY COIL  HEAT', K, 't')
# RL4 coil supply and 24 V indicator, drawn with net flags
y0 = 84.0
ax.text(100.0, y0 - 5.2, 'Heat relay RL4: closed only while a fan speed is called', fontsize=7.6, color=NEW, fontweight='bold')
for i, s in enumerate(('H', 'M', 'L')):
    yy = y0 - 2.6 + 2.6 * i
    flag(101.5, yy, s); wire((101.5, yy), (108.0, yy)); diode(104.8, yy, f'D{13 + i}', left=False)
wire((108.0, y0 - 2.6), (108.0, y0 + 2.6)); dot(108.0, y0); wire((108.0, y0), (133.0, y0)); res(112.5, y0, 'R4', '68 Ω')
yr = y0 + 7.0
wire((114.0, yr), (133.0, yr)); flag(114.0, yr, 'C')
dot(118.5, y0); dot(118.5, yr); wire((118.5, y0), (118.5, y0 + 1.35)); wire((118.5, y0 + 2.05), (118.5, yr))
ax.plot([117.4, 119.6], [y0 + 1.35, y0 + 1.35], c=K, lw=1.6, zorder=4); ax.plot([117.4, 119.6], [y0 + 2.05, y0 + 2.05], c=K, lw=1.6, zorder=4)
ax.text(118.5, y0 + 8.4, 'C4 100 µF', fontsize=6.8, color=D, fontweight='bold', va='top', ha='center')
ax.add_patch(Rectangle((131.3, y0 + 0.6), 3.4, yr - y0 - 1.2, fc='#fff7e0', ec=K, lw=1.3, zorder=4)); wire((133.0, y0), (133.0, y0 + 0.6)); wire((133.0, yr), (133.0, yr - 0.6))
ax.text(133.0, (y0 + yr) / 2, 'RL4', ha='center', va='center', fontsize=7.6, fontweight='bold', zorder=5, rotation=90)
led(127.5, y0, yr, 'LD5', 'R9', '10k', c=NEW)
yi = 74.0
ax.text(112.0, yi - 2.4, '24 V indicator', fontsize=7.6, color=NEW, fontweight='bold')
flag(114.5, yi, 'R'); wire((114.5, yi), (136.5, yi)); diode(118.5, yi, 'D16', left=False); res(124.5, yi, 'R8', '4k7')
ax.add_patch(Polygon([(129.6, yi - 0.85), (129.6, yi + 0.85), (131.3, yi)], fc=NEW, ec=NEW, zorder=4)); ax.plot([131.3, 131.3], [yi - 0.85, yi + 0.85], c=NEW, lw=1.5, zorder=4)
ax.text(130.4, yi - 1.3, 'LD4', ha='center', va='bottom', fontsize=6.6, color=NEW); flag(136.5, yi, 'C', side='r')

notes = ('Rev C of the fan coil relay board. Same tabs, thermostat strip and jumpers as the original PC-01-4000 (rev A), so it wires the same way. Changes are marked in green.\n'
         'Speed relays chained through their normally closed contacts. Relays are TE RT1 16 A changeover types (RTD14024). Coil supplies re-valued: 120 Ω and 47 µF 105 °C.\n'
         'W1 reaches the HEAT tab only through RL4. Resettable fuse in the 24 V secondary. LEDs: one per speed relay, 24 V present, heat enabled.\n'
         'Not built or tested. The transformer pin layout is an estimate.')
ax.text(1.5, 95.0, notes, fontsize=7.6, color=K, va='top', linespacing=1.5)
ax.set_xlim(-1, 142); ax.set_ylim(102, 0); ax.set_aspect('equal'); ax.axis('off')
fig.savefig('out/schematic.png', bbox_inches='tight', pad_inches=0.15)
fig.savefig('out/schematic.pdf', bbox_inches='tight', pad_inches=0.15)
print('ok')
