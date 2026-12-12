import json, math, sys, itertools
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from design import *

def pad_geom(p):
    x, y, sx, sy = p['x'], p['y'], p['sx'], p['sy']
    if abs(sx - sy) < 1e-6: return Point(x, y).buffer(sx / 2, 32)
    r = min(sx, sy) / 2
    if sx > sy: ln = LineString([(x - (sx / 2 - r), y), (x + (sx / 2 - r), y)])
    else: ln = LineString([(x, y - (sy / 2 - r)), (x, y + (sy / 2 - r))])
    return ln.buffer(r, 32)

def seg_geom(s):
    a, b = tuple(s['a']), tuple(s['b'])
    if a == b: return Point(a).buffer(s['w'] / 2, 32)
    return LineString([a, b]).buffer(s['w'] / 2, 32)

def check(routes, verbose=True):
    errs = []
    # elements: (net, layers, geom, kind, tag)
    E = []
    for p in PADS: E.append((netname(p), 'FB', pad_geom(p), 'pad', f"{p['ref']}.{p['pin']}"))
    for net, r in routes.items():
        for s in r['segs']: E.append((net, s['layer'], seg_geom(s), 'seg', ''))
        for v in r['vias']: E.append((net, 'FB', Point(v['x'], v['y']).buffer(VIA_D / 2, 32), 'via', f"via@{v['x']},{v['y']}"))
    # connectivity
    for net in NETS:
        el = [e for e in E if e[0] == net]
        par = list(range(len(el)))
        def find(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        for i, j in itertools.combinations(range(len(el)), 2):
            if set(el[i][1]) & set(el[j][1]) and el[i][2].intersects(el[j][2]):
                par[find(i)] = find(j)
        roots = {find(i) for i, e in enumerate(el) if e[3] == 'pad'}
        if len(roots) != 1: errs.append(f'OPEN {net}: {len(roots)} islands')
        if len({find(i) for i in range(len(el))}) != 1: errs.append(f'DANGLING copper on {net}')
    # clearance
    worst = {}
    for L in 'FB':
        per = {}
        for e in E:
            if L in e[1]: per.setdefault(e[0], []).append(e[2])
        per = {n: unary_union(g) for n, g in per.items()}
        names = sorted(per)
        for a, b in itertools.combinations(names, 2):
            need = clr(a, b)
            d = per[a].distance(per[b])
            key = ('HV-LV' if is_hv(a) != is_hv(b) else ('HV-HV' if is_hv(a) else 'LV-LV'))
            if key == 'HV-HV' and switched(a) and switched(b): key = 'across-contact'
            elif key == 'HV-HV' and '~T1.2' in (a, b): key = 'unused-T1-pin'
            if key not in worst or d < worst[key][0]: worst[key] = (round(d, 3), a, b, L)
            if d < need - 1e-6: errs.append(f'CLEARANCE {L} {a} / {b}: {d:.3f} < {need}')
        # edge and holes
        allcu = unary_union(list(per.values()))
        inner = box(EDGE_CLR, EDGE_CLR, W - EDGE_CLR, H - EDGE_CLR)
        if not inner.contains(allcu): errs.append(f'EDGE {L}: copper within {EDGE_CLR} mm of the board edge')
        for hx, hy in HOLES:
            d = allcu.distance(Point(hx, hy)) - HOLE_D / 2
            worst.setdefault('hole', (9e9,))
            if d < worst['hole'][0]: worst['hole'] = (round(d, 3), f'{hx},{hy}', L)
            if d < 1.5 - 1e-6: errs.append(f'HOLE {L} at {hx},{hy}: copper {d:.2f} mm from hole edge')
        for hx, hy, hd in PINHOLES:
            d = allcu.distance(Point(hx, hy)) - hd / 2
            worst['pin-hole'] = min(worst.get('pin-hole', (9e9,)), (round(d, 3), f'{hx},{hy}', L))
            if d < PIN_KEEP - 1e-6: errs.append(f'PINHOLE {L} at {hx},{hy}: copper {d:.2f} mm from hole edge')
    # drills: via/pad holes not overlapping
    holes = [(p['x'], p['y'], p['drill'], netname(p)) for p in PADS]
    for net, r in routes.items():
        holes += [(v['x'], v['y'], VIA_DRILL, net) for v in r['vias']]
    md = 9e9
    for (x1, y1, d1, n1), (x2, y2, d2, n2) in itertools.combinations(holes, 2):
        g = math.hypot(x1 - x2, y1 - y2) - d1 / 2 - d2 / 2
        md = min(md, g)
        if g < 0.5: errs.append(f'DRILL spacing {g:.2f} between {n1} and {n2} at {x1},{y1}')
    worst['drill-drill'] = (round(md, 3),)
    for net, r in routes.items():
        if net in HV:
            if r['vias']: errs.append(f'VIA on line-voltage net {net}')
            bad = {s['layer'] for s in r['segs']} - {HV_LAYER.get(net, 'B')}
            if bad: errs.append(f'LAYER {net} has copper on {bad}')
    for (x0, y0, x1, y1) in TOP_KEEPOUT:
        ko = box(x0, y0, x1, y1)
        for net, r in routes.items():
            for s in r['segs']:
                if s['layer'] == 'F' and seg_geom(s).intersects(ko): errs.append(f'TOP copper of {net} under the transformer body'); break
    unrouted = [n for n in NETS if n not in routes]
    if unrouted: errs.append(f'UNROUTED {unrouted}')
    return errs, worst

if __name__ == '__main__':
    routes = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'routes.json'))
    errs, worst = check(routes)
    print('minimum spacings found:'); [print('  ', k, v) for k, v in worst.items()]
    print(len(errs), 'DRC errors'); [print('  ', e) for e in errs[:60]]
