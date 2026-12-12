import json, math, os, csv, collections
from design import *
from gerbonara.newstroke import Newstroke

OUT = 'out'; FAB = os.path.join(OUT, 'fab')
os.makedirs(FAB, exist_ok=True)
routes = json.load(open('routes.json'))
font = Newstroke()

# ------------------------------------------------------------------ silkscreen primitives
SILK = []          # (x1,y1,x2,y2,w)
def sl(x1, y1, x2, y2, w=0.15): SILK.append((x1, y1, x2, y2, w))
def srect(x0, y0, x1, y1, w=0.15):
    sl(x0, y0, x1, y0, w); sl(x1, y0, x1, y1, w); sl(x1, y1, x0, y1, w); sl(x0, y1, x0, y0, w)
def scircle(cx, cy, r, w=0.15, n=48):
    pts = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
    for a, b in zip(pts, pts[1:]): sl(*a, *b, w)
def stext(x, y, s, size=1.2, w=0.15, rot=0, h='center', v='middle'):
    if rot == 90:      # reads bottom to top
        for stroke in font.render(s, size=size, x0=0, y0=0, rotation=0, h_align=h, v_align=v):
            for a, b in zip(stroke, stroke[1:]): sl(x + a[1], y - a[0], x + b[1], y - b[0], w)
        return
    for stroke in font.render(s, size=size, x0=x, y0=y, rotation=rot, h_align=h, v_align=v):
        for a, b in zip(stroke, stroke[1:]): sl(a[0], a[1], b[0], b[1], w)

for c in COMPS:
    k = c['kind']
    if k == 'relay':
        srect(*c['rect'], w=0.2)
        lx, ly = c['label']; stext(lx, ly - 1.2, c['ref'], 1.6, 0.2); stext(lx, ly + 1.4, 'G5LE-14 24VDC', 0.9, 0.12)
    elif k == 'conn':
        srect(*c['rect'], w=0.2); stext(c['x0'] + 5.08, 1.9, c['ref'], 1.0, 0.13)
        for i, nm in enumerate(c['names']): stext(c['x0'] + 5.08 * i, 14.4, nm, 1.1, 0.15)
    elif k == 'tab':
        srect(*c['rect'], w=0.15); x, y = c['at']
        if c['side'] == 'L': stext(x + 2.54, y - 3.1, f"{c['ref']}  {c['text']}", 1.1, 0.15)
        elif c['side'] == 'R': stext(x - 2.6, y, f"{c['text']}  {c['ref']}", 1.1, 0.15, h='right')
        else: stext(x, y - 3.0, c['ref'], 1.0, 0.13); stext(x, y + 8.3, c['text'], 1.0, 0.14)
    elif k == 'xfmr':
        srect(*c['rect'], w=0.2); stext(*c['label'], 'T1  25 VA  SEE README FOR PART', 1.2, 0.16)
        for kk, (net, y) in PRI.items():
            if net: stext(XP + 2.4, y, {'N': '0', 'T120': '120', 'T208': '208', 'T230': '230', 'T277': '277'}[net], 1.0, 0.13, h='left')
        for kk, (net, y) in SEC.items():
            if net: stext(XS - 2.4, y, '24V ' + net, 1.0, 0.13, h='right')
    elif k == 'jumper':
        srect(*c['rect'], w=0.15)
    elif k == 'ecap':
        cx, cy, r = c['circle']; scircle(cx, cy, r)
        px_, py_ = c['plus']; sl(px_ + 2.3, py_ - 2.0, px_ + 3.3, py_ - 2.0); sl(px_ + 2.8, py_ - 2.5, px_ + 2.8, py_ - 1.5)
        stext(cx, cy + r + 1.1, c['ref'], 1.0, 0.13)
    elif k in ('res', 'diode'):
        xl, xr, y = c['axial']; bl = 6.3 if k == 'res' else 5.2
        x0, x1 = (xl + xr) / 2 - bl / 2, (xl + xr) / 2 + bl / 2
        srect(x0, y - 1.25, x1, y + 1.25); sl(xl + 1.2, y, x0, y); sl(x1, y, xr - 1.2, y)
        if k == 'diode':
            bx = x1 - 0.9 if c['band'] == 'r' else x0 + 0.9
            sl(bx, y - 1.25, bx, y + 1.25, 0.3)
            stext((xl + xr) / 2 + (-0.5 if c['band'] == 'r' else 0.5), y, c['ref'], 0.9, 0.12)
        else:
            stext((xl + xr) / 2, y, c['ref'], 1.0, 0.13)
stext(38.27, 17.6, 'JP2 FLOAT SW', 1.0, 0.13)
stext(74.2, 20.5, 'JP3 G-R', 1.0, 0.13, h='left')
stext(23.0, 86.0, 'LINE VOLTAGE INPUTS', 1.5, 0.2, rot=90)
stext(112.0, 131.2, 'TO FAN MOTOR', 1.4, 0.18)
stext(122.9, 31.0, 'EH RELAY COIL', 1.2, 0.16, rot=90)
stext(122.9, 70.5, 'SPEED SELECT', 1.2, 0.16, rot=90)
stext(122.9, 112.5, '24 VAC', 1.2, 0.16, rot=90)
stext(119.9, 70.5, 'REMOVE SPEED SELECT JUMPER P18-P17 IF A 3 SPEED SWITCH IS CONNECTED', 0.85, 0.12, rot=90)
stext(47.0, 110.5, 'CAUTION', 1.9, 0.24)
stext(47.0, 114.2, 'ELECTRICAL HAZARD', 1.2, 0.16)
stext(47.0, 116.8, 'DISCONNECT ALL POWER', 1.2, 0.16)
stext(47.0, 119.4, 'BEFORE SERVICING', 1.2, 0.16)
stext(47.0, 124.4, 'FAN COIL RELAY BOARD', 1.4, 0.18)
stext(47.0, 127.2, 'REPRODUCTION REV A', 1.2, 0.16)
stext(47.0, 129.8, 'CIRCUIT OF PC-01-4000', 1.0, 0.13)
stext(47.0, 132.0, 'NOT AN OEM PART - UNTESTED', 1.0, 0.13)
# keep silk off the solder-mask openings
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from drc import pad_geom, seg_geom
openings = unary_union([pad_geom(p).buffer(0.25) for p in PADS] + [Point(h).buffer(HOLE_D / 2 + 0.3) for h in HOLES] + [Point(x, y).buffer(d / 2 + 0.3) for x, y, d in PINHOLES])
clipped = []
for (x1, y1, x2, y2, w) in SILK:
    g = LineString([(x1, y1), (x2, y2)]).difference(openings)
    for part in ([g] if g.geom_type == 'LineString' else getattr(g, 'geoms', [])):
        if part.is_empty or part.length < 0.05: continue
        (a, b) = part.coords[0], part.coords[-1]; clipped.append((a[0], a[1], b[0], b[1], w))
SILK = clipped

# ------------------------------------------------------------------ gerber writer
def fmt(v): return str(int(round(v * 1e6)))
class Gerber:
    def __init__(self, func, polarity='Positive'):
        self.ap = {}; self.body = []; self.func = func; self.pol = polarity; self.cur = None
    def aperture(self, key):
        if key not in self.ap: self.ap[key] = 10 + len(self.ap)
        d = self.ap[key]
        if d != self.cur: self.body.append(f'D{d}*'); self.cur = d
    def flash(self, x, y, sx, sy=None):
        if sy is None or abs(sx - sy) < 1e-6: self.aperture(('C', round(sx, 4)))
        else: self.aperture(('O', round(sx, 4), round(sy, 4)))
        self.body.append(f'X{fmt(x)}Y{fmt(H - y)}D03*')
    def line(self, x1, y1, x2, y2, w):
        self.aperture(('C', round(w, 4)))
        self.body.append(f'X{fmt(x1)}Y{fmt(H - y1)}D02*'); self.body.append(f'X{fmt(x2)}Y{fmt(H - y2)}D01*')
    def write(self, path):
        with open(path, 'w') as f:
            f.write('%TF.GenerationSoftware,relayboard,export.py,1.0*%\n')
            f.write(f'%TF.FileFunction,{self.func}*%\n%TF.FilePolarity,{self.pol}*%\n')
            f.write('%FSLAX46Y46*%\n%MOMM*%\n%LPD*%\nG01*\n')
            for key, d in self.ap.items():
                if key[0] == 'C': f.write(f'%ADD{d}C,{key[1]:.4f}*%\n')
                else: f.write(f'%ADD{d}O,{key[1]:.4f}X{key[2]:.4f}*%\n')
            f.write('\n'.join(self.body) + '\nM02*\n')

MASK_EXP = 0.1
cu = {'F': Gerber('Copper,L1,Top'), 'B': Gerber('Copper,L2,Bot')}
mask = {'F': Gerber('Soldermask,Top', 'Negative'), 'B': Gerber('Soldermask,Bot', 'Negative')}
for L in 'FB':
    for p in PADS:
        cu[L].flash(p['x'], p['y'], p['sx'], p['sy'])
        mask[L].flash(p['x'], p['y'], p['sx'] + MASK_EXP, p['sy'] + MASK_EXP)
    for net, r in routes.items():
        for s in r['segs']:
            if s['layer'] == L: cu[L].line(*s['a'], *s['b'], s['w'])
        for v in r['vias']: cu[L].flash(v['x'], v['y'], VIA_D)
    for h in HOLES: mask[L].flash(h[0], h[1], HOLE_D + 0.4)
    for x, y, d in PINHOLES: mask[L].flash(x, y, d + 0.4)
silk = Gerber('Legend,Top')
for (x1, y1, x2, y2, w) in SILK: silk.line(x1, y1, x2, y2, w)
edge = Gerber('Profile,NP')
for a, b in (((0, 0), (W, 0)), ((W, 0), (W, H)), ((W, H), (0, H)), ((0, H), (0, 0))): edge.line(*a, *b, 0.1)
N = 'fcrb-revA'
cu['F'].write(f'{FAB}/{N}-F_Cu.gbr'); cu['B'].write(f'{FAB}/{N}-B_Cu.gbr')
mask['F'].write(f'{FAB}/{N}-F_Mask.gbr'); mask['B'].write(f'{FAB}/{N}-B_Mask.gbr')
silk.write(f'{FAB}/{N}-F_Silkscreen.gbr'); edge.write(f'{FAB}/{N}-Edge_Cuts.gbr')

def excellon(path, holes, plated):
    tools = sorted({d for _, _, d in holes})
    with open(path, 'w') as f:
        f.write('M48\n; DRILL file {} holes\n'.format('plated' if plated else 'non-plated'))
        f.write('; #@! TF.FileFunction,{},1,2,{}\n'.format('Plated' if plated else 'NonPlated', 'PTH' if plated else 'NPTH'))
        f.write('FMAT,2\nMETRIC\n')
        for i, d in enumerate(tools): f.write(f'T{i+1}C{d:.3f}\n')
        f.write('%\nG90\nG05\n')
        for i, d in enumerate(tools):
            f.write(f'T{i+1}\n')
            for x, y, dd in holes:
                if dd == d: f.write(f'X{x:.3f}Y{H - y:.3f}\n')
        f.write('T0\nM30\n')
pth = [(p['x'], p['y'], p['drill']) for p in PADS]
for r in routes.values(): pth += [(v['x'], v['y'], VIA_DRILL) for v in r['vias']]
excellon(f'{FAB}/{N}-PTH.drl', pth, True)
excellon(f'{FAB}/{N}-NPTH.drl', [(x, y, HOLE_D) for x, y in HOLES] + [(x, y, d) for x, y, d in PINHOLES], False)

# ------------------------------------------------------------------ BOM / netlist / placement
NOTE = {
 'Omron G5LE-14 DC24': 'Sealed SPDT, 24 VDC coil 1440 ohm. As fitted on the original (date code 0493W9). Only the normally open contact is used.',
 '300R 0.25W 5%': 'Carbon film, axial. Read from the colour bands (orange black brown gold); the patent application also says 300 ohm.',
 '33uF 50V': 'Radial electrolytic, 2.5 mm pitch. VALUE NOT CONFIRMED: the patent application says "330" with no unit, the can on the original looks 5 to 6.3 mm across. Measure an original before ordering.',
 '1N4004': 'DO-41, 10 mm lead pitch. Marking on the original reads as 1N400x.',
 'Transformer 25 VA, 0-120-208-230-277 V to 24 V, PCB pins': 'Signal Transformer B-2167B on the original. No public datasheet found. Pin positions on this board are scaled from photos and must be checked against the part you can get.',
 'PCB quick-connect tab 6.35 x 0.81 mm, two legs on 5.08 mm': 'AMP-marked on the original. For example TE 62409-1; check the leg pattern against the part you buy.',
 'Terminal block 3-pole 5.08 mm, screw': 'Green screw terminal blocks on the original. Any 3-pole 5.08 mm block fits.',
 'Header 2-pin 2.54 mm with shunt': 'JP2 bridges S1 to C (pull it when a float switch is wired in). JP3 bridges R to G.',
}
groups = collections.OrderedDict()
for c in COMPS: groups.setdefault(c['value'], []).append(c['ref'])
with open(f'{OUT}/bom.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Qty', 'References', 'Value / part', 'Notes'])
    for val, refs in groups.items(): w.writerow([len(refs), ' '.join(refs), val, NOTE.get(val, '')])
PAT = 'patent application US 2009/0243535 FIG. 5'
SRC = {n: PAT for n in NETS}
SRC['G'] = 'Krueger FCRB manual (G is used with JP3 removed; JP3 joins G to R). Not in the patent figure, where this tab sits on R. Medium confidence.'
SRC['R'] += '; JP3 from the Krueger FCRB manual'
SRC['MP'] += '; component-side run and via seen on the original'
for n in ('HI', 'MED', 'LO'): SRC[n] += '; contact-to-tab copper seen on the solder side of the original'
with open(f'{OUT}/netlist.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Net', 'Class', 'Trace width mm', 'Pins', 'Basis'])
    for n in sorted(NETS):
        w.writerow([n, 'line' if n in HV else '24V', width(n), ' '.join(f"{p['ref']}.{p['pin']}" for p in NETS[n]), SRC[n]])
    for p in PADS:
        if p['net'] is None:
            why = {'RL': 'normally closed contact, not used', 'T1': 'transformer pin with no winding end assumed', 'TS': 'convenience terminal, no copper (manual and patent figure)'}[p['ref'][:2]]
            w.writerow([netname(p), 'line' if p['hv'] else '24V', '', f"{p['ref']}.{p['pin']}", why])
with open(f'{OUT}/placement.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Ref', 'Pin', 'X mm', 'Y mm', 'Drill mm', 'Pad mm', 'Net'])
    for p in PADS: w.writerow([p['ref'], p['pin'], p['x'], p['y'], p['drill'], f"{p['sx']}x{p['sy']}", netname(p)])
json.dump(dict(silk=SILK), open('silk.json', 'w'))
print('fab files:', sorted(os.listdir(FAB)))
print('silk strokes', len(SILK), ' drills', len(pth), ' vias', sum(len(r['vias']) for r in routes.values()))
