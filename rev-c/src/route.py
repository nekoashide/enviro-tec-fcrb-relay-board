import json, math, heapq, time, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
from design import *

G = 0.5; PPG = 4; PPM = PPG / G
NX = int(round(W / G)) + 1; NY = int(round(H / G)) + 1
IW = (NX - 1) * PPG + 1; IH = (NY - 1) * PPG + 1
MARGIN = 0.18
INF = float('inf')
px = lambda v: v * PPM

def draw_seg(d, a, b, w):
    d.line([px(a[0]), px(a[1]), px(b[0]), px(b[1])], fill=1, width=max(1, int(round(px(w)))))
    r = w / 2
    for (x, y) in (a, b):
        d.ellipse([px(x - r), px(y - r), px(x + r), px(y + r)], fill=1)

def draw_item(d, it):
    t = it['t']
    if t == 'seg':
        draw_seg(d, it['a'], it['b'], it['w'])
    else:
        x, y, sx, sy = it['x'], it['y'], it['sx'], it['sy']
        if abs(sx - sy) < 1e-6:
            r = sx / 2; d.ellipse([px(x - r), px(y - r), px(x + r), px(y + r)], fill=1)
        else:
            r = min(sx, sy) / 2
            if sx > sy: a, b = (x - (sx / 2 - r), y), (x + (sx / 2 - r), y)
            else: a, b = (x, y - (sy / 2 - r)), (x, y + (sy / 2 - r))
            draw_seg(d, a, b, 2 * r)

xs = np.arange(NX) * G; ys = np.arange(NY) * G
X, Y = np.meshgrid(xs, ys)
EDGE = np.minimum.reduce([X, W - X, Y, H - Y])
HOLED = np.full((NY, NX), 1e9)
for hx, hy in HOLES: HOLED = np.minimum(HOLED, np.hypot(X - hx, Y - hy))
PIND = np.full((NY, NX), 1e9)
for hx, hy, hd in PINHOLES: PIND = np.minimum(PIND, np.hypot(X - hx, Y - hy) - hd / 2)

def masks_for(net, items):
    hw = width(net) / 2
    free = np.ones((2, NY, NX), bool)
    base = (EDGE >= EDGE_CLR + hw) & (HOLED >= HOLE_KEEP + hw) & (PIND >= PIN_KEEP + hw + MARGIN)
    viaok = (EDGE >= EDGE_CLR + VIA_D / 2) & (HOLED >= HOLE_KEEP + VIA_D / 2) & (PIND >= PIN_KEEP + VIA_D / 2 + MARGIN)
    if net not in HV:
        for (x0, y0, x1, y1) in LV_KEEPOUT:
            ko = (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
            base = base & ~ko; viaok = viaok & ~ko
    else:
        for (x0, y0, x1, y1) in HV_KEEPOUT:
            ko = (X >= x0) & (X <= x1) & (Y >= y0) & (Y <= y1)
            base = base & ~ko
    for li, L in enumerate('FB'):
        free[li] = base
        if L == 'F':
            for (x0, y0, x1, y1) in TOP_KEEPOUT:
                free[li] = free[li] & ~((X >= x0 - hw) & (X <= x1 + hw) & (Y >= y0 - hw) & (Y <= y1 + hw))
        groups = {}
        for it in items:
            if it['net'] == net or it['layer'] not in (L, '*'): continue
            groups.setdefault(clr(net, it['net']), []).append(it)
        for c, its in groups.items():
            img = Image.new('1', (IW, IH), 0); d = ImageDraw.Draw(img)
            for it in its: draw_item(d, it)
            a = np.array(img, dtype=bool)
            dn = (ndimage.distance_transform_edt(~a) / PPM)[::PPG, ::PPG]
            free[li] &= dn >= hw + c + MARGIN
            viaok &= dn >= VIA_D / 2 + c + MARGIN
    return free, viaok

DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]

def astar(free, viaok, tree, tgt, ownpad, dcost, allow_via, via_cost=12.0, turn=0.6, hw=1.1):
    fr = free.reshape(-1).tolist(); vo = viaok.reshape(-1).tolist(); op = ownpad.reshape(-1).tolist()
    tg = tgt.reshape(-1).tolist()
    h = (ndimage.distance_transform_edt(~tgt)).reshape(-1).tolist()
    N2 = NY * NX
    best = {}
    parent = {}
    heap = []
    for (l, iy, ix) in tree:
        s = (l * N2 + iy * NX + ix) * 9 + 8
        best[s] = 0.0
        heapq.heappush(heap, (hw * h[iy * NX + ix], 0.0, s))
    pops = 0
    while heap:
        f, g, s = heapq.heappop(heap)
        if g > best.get(s, INF): continue
        pops += 1
        d = s % 9; c = s // 9; l = c // N2; r = c % N2; iy = r // NX; ix = r % NX
        if tg[r]:
            path = []
            while True:
                dd = s % 9; cc = s // 9
                path.append((cc // N2, (cc % N2) // NX, (cc % N2) % NX))
                if s not in parent: break
                s = parent[s]
            path.reverse()
            return path, pops
        lo = l * N2
        dc = dcost[l]
        for nd in range(8):
            dx, dy = DIRS[nd]
            jx = ix + dx; jy = iy + dy
            if jx < 0 or jy < 0 or jx >= NX or jy >= NY: continue
            rr = jy * NX + jx
            if not fr[lo + rr]: continue
            if dx and dy:
                if not (fr[lo + iy * NX + jx] and fr[lo + jy * NX + ix]): continue
            step = dc[nd]
            if d != 8 and nd != d:
                df = (nd - d) % 8
                if df > 4: df = 8 - df
                if df > 2: continue
                step += turn * df
            ng = g + step
            ns = (lo + rr) * 9 + nd
            if ng < best.get(ns, INF):
                best[ns] = ng; parent[ns] = s
                heapq.heappush(heap, (ng + hw * h[rr], ng, ns))
        ol = 1 - l
        if fr[ol * N2 + r]:
            if op[r]: cst = 0.01
            elif allow_via and vo[r]: cst = via_cost
            else: cst = None
            if cst is not None:
                ng = g + cst; ns = (ol * N2 + r) * 9 + 8
                if ng < best.get(ns, INF):
                    best[ns] = ng; parent[ns] = s
                    heapq.heappush(heap, (ng + hw * h[r], ng, ns))
    return None, pops

def node(p): return (int(round(p['y'] / G)), int(round(p['x'] / G)))

def pad_items():
    its = []
    for p in PADS:
        its.append(dict(t='pad', net=netname(p), layer='*', x=p['x'], y=p['y'], sx=p['sx'], sy=p['sy']))
    return its

def seed_segs(net):
    return [dict(t='seg', net=net, layer=sd['layer'], a=tuple(sd['pts'][i]), b=tuple(sd['pts'][i + 1]), w=sd['w'])
            for sd in PRESEED.get(net, []) for i in range(len(sd['pts']) - 1)]

def route_net(net, items, dcost, allow_via, log, via_cost=12.0):
    pads = NETS[net]
    seeded = {tuple(k) for sd in PRESEED.get(net, []) for k in sd['pads']}
    free, viaok = masks_for(net, items)
    if net in HV: free['FB'.index(HV_LAYER.get(net, 'B')) ^ 1] = False   # line-voltage copper: one layer per net, no vias
    ownpad = np.zeros((NY, NX), bool)
    for p in pads:
        iy, ix = node(p); ownpad[iy, ix] = True; free[:, iy, ix] = True
    viaok &= ~ownpad
    assert (pads[0]['ref'], pads[0]['pin']) not in seeded
    remaining = [p for p in pads[1:] if (p['ref'], p['pin']) not in seeded]
    iy, ix = node(pads[0]); tree = {(0, iy, ix), (1, iy, ix)}
    segs = seed_segs(net); vias = []
    w = width(net)
    while remaining:
        tgt = np.zeros((NY, NX), bool)
        for p in remaining:
            iy, ix = node(p); tgt[iy, ix] = True
        path, pops = astar(free, viaok, tree, tgt, ownpad, dcost, allow_via, via_cost=via_cost)
        if path is None:
            log(f'  !! {net}: no path to {[p["ref"]+"."+p["pin"] for p in remaining]} ({pops} pops)')
            return None
        l, iy, ix = path[-1]
        hit = [p for p in remaining if node(p) == (iy, ix)]
        for p in hit: remaining.remove(p)
        for (l, iy, ix) in path:
            tree.add((l, iy, ix))
            if ownpad[iy, ix]: tree.add((1 - l, iy, ix))
        # to segments
        run = [path[0]]
        def flush(run):
            if len(run) < 2: return
            pts = [(n[2] * G, n[1] * G) for n in run]; L = 'FB'[run[0][0]]
            a = pts[0]; prev = pts[0]; dprev = None
            for q in pts[1:]:
                dcur = (round(q[0] - prev[0], 3), round(q[1] - prev[1], 3))
                if dprev is not None and dcur != dprev:
                    segs.append(dict(t='seg', net=net, layer=L, a=a, b=prev, w=w)); a = prev
                dprev = dcur; prev = q
            segs.append(dict(t='seg', net=net, layer=L, a=a, b=prev, w=w))
        for n in path[1:]:
            if n[0] != run[-1][0]:
                flush(run)
                if not ownpad[n[1], n[2]]:
                    vias.append(dict(t='via', net=net, layer='*', x=n[2] * G, y=n[1] * G, sx=VIA_D, sy=VIA_D))
                    tree.add((0, n[1], n[2])); tree.add((1, n[1], n[2]))
                run = [n]
            else:
                run.append(n)
        flush(run)
    # stubs for off-grid pads
    for p in pads:
        iy, ix = node(p); nx_, ny_ = ix * G, iy * G
        if abs(nx_ - p['x']) > 1e-6 or abs(ny_ - p['y']) > 1e-6:
            layers = {s['layer'] for s in segs if (abs(s['a'][0] - nx_) < 1e-6 and abs(s['a'][1] - ny_) < 1e-6) or (abs(s['b'][0] - nx_) < 1e-6 and abs(s['b'][1] - ny_) < 1e-6)}
            for L in layers:
                segs.append(dict(t='seg', net=net, layer=L, a=(p['x'], p['y']), b=(nx_, ny_), w=w))
    return segs, vias

# line tab column, and everything below the coil pins of each speed relay (no 24 V copper between coil and contact rows)
LV_KEEPOUT = [(0.0, 20.0, 33.0, 152.4), (60.0, 98.0, 108.0, 152.4), (108.0, 93.0, 121.0, 152.4), (121.0, 88.0, 134.0, 152.4)]
HV_KEEPOUT = [(33.0, 0.0, 152.4, 18.0), (133.0, 0.0, 152.4, 152.4), (83.0, 18.0, 134.0, 92.0)]     # thermostat strip, 24 V tabs, coil supplies

def refine(routed, order, passes=2, hvc=(2.2, 2.2, 1.0, 1.0), lvc=(1.0, 1.0, 1.3, 1.3), via_cost=25.0):
    def length(r_): return sum(math.hypot(s['a'][0] - s['b'][0], s['a'][1] - s['b'][1]) for s in r_['segs'])
    for ps in range(passes):
        changed = 0
        for net in order:
            if net in PREROUTE: continue
            others = pad_items()
            for n2, r2 in routed.items():
                if n2 != net: others += r2['segs'] + r2['vias']
            if net in HV: res = route_net(net, others, mk_dcost(*hvc), False, lambda s: None)
            else: res = route_net(net, others, mk_dcost(*lvc), True, lambda s: None, via_cost=via_cost)
            if res is None: continue
            new = dict(segs=res[0], vias=res[1])
            old = routed[net]
            score = lambda r_: length(r_) + 12 * len(r_['vias'])
            if score(new) < score(old) - 0.5:
                routed[net] = new; changed += 1
        TL = sum(length(r_) for r_ in routed.values()); NV = sum(len(r_['vias']) for r_ in routed.values())
        print(f'refine pass {ps+1}: {changed} nets improved, total {TL:.0f} mm, {NV} vias', flush=True)
        if not changed: break
    return routed

def mk_dcost(fh, fv, bh, bv):
    out = []
    for h_, v_ in ((fh, fv), (bh, bv)):
        row = []
        for dx, dy in DIRS:
            if dx and dy: row.append(1.4142 * (h_ + v_) / 2)
            elif dx: row.append(h_)
            else: row.append(v_)
        out.append(row)
    return out

def hpwl(net):
    xs_ = [p['x'] for p in NETS[net]]; ys_ = [p['y'] for p in NETS[net]]
    return max(xs_) - min(xs_) + max(ys_) - min(ys_)

def run(order, outfile='routes.json', verbose=True, hvc=(2.2, 2.2, 1.0, 1.0), lvc=(1.0, 1.0, 1.7, 1.7), via_cost=12.0):
    t0 = time.time()
    def log(s):
        if verbose: print(s, flush=True)
    items = pad_items(); routed = {}; failed = []
    for net, polys in PREROUTE.items():
        segs = [dict(t='seg', net=net, layer='B', a=tuple(pl[i]), b=tuple(pl[i + 1]), w=width(net))
                for pl in polys for i in range(len(pl) - 1)]
        routed[net] = dict(segs=segs, vias=[]); items += segs
    for net in PRESEED:
        items += seed_segs(net)      # hand-placed links other nets must avoid
    for net in order:
        if net in PREROUTE: continue
        t1 = time.time()
        if net in HV: res = route_net(net, items, mk_dcost(*hvc), False, log)
        else: res = route_net(net, items, mk_dcost(*lvc), True, log, via_cost=via_cost)
        if res is None: failed.append(net); continue
        segs, vias = res
        items += segs[len(seed_segs(net)):] + vias; routed[net] = dict(segs=segs, vias=vias)
        L = sum(math.hypot(s['a'][0] - s['b'][0], s['a'][1] - s['b'][1]) for s in segs)
        log(f'{net:6s} {len(segs):3d} segs {len(vias)} vias {L:7.1f} mm  {time.time()-t1:5.1f}s')
    json.dump(routed, open(outfile, 'w'))
    TL = sum(math.hypot(s['a'][0] - s['b'][0], s['a'][1] - s['b'][1]) for r_ in routed.values() for s in r_['segs'])
    NV = sum(len(r_['vias']) for r_ in routed.values())
    print(f'done in {time.time()-t0:.0f}s, failed: {failed}, total {TL:.0f} mm, {NV} vias', flush=True)
    return routed, failed, TL, NV

ORDER_HV = ['T120', 'T208', 'T277', 'T230', 'N12', 'N23', 'HI', 'MED', 'LO', 'N', 'MP']
FIRST = ['BP1', 'BP2', 'BP3', 'RP1', 'RP2', 'RP3', 'RP4', 'BN1', 'BN2', 'BN3', 'AP', 'PWA', 'LD1K', 'LD2K', 'LD3K', 'LD4K', 'LD5K', 'RT']
BUS = ['C', 'R', 'S1', 'G']
if __name__ == '__main__':
    rest = [n for n in NETS if n not in HV and n not in FIRST and n not in BUS]
    rest.sort(key=hpwl)
    assert set(ORDER_HV) == HV and set(ORDER_HV + FIRST + BUS + rest) == set(NETS)
    variants = {
        'a': dict(order=ORDER_HV + FIRST + BUS + rest),
        'b': dict(order=ORDER_HV + FIRST + rest + BUS),
        'e': dict(order=ORDER_HV + FIRST + BUS + rest, lvc=(1.0, 1.0, 1.3, 1.3), via_cost=25.0),
        'f': dict(order=ORDER_HV + FIRST + rest + BUS, lvc=(1.0, 1.0, 1.3, 1.3), via_cost=25.0),
    }
    which = sys.argv[1:] or ['a', 'b', 'e', 'f']
    best = None
    for k in which:
        print('variant', k, flush=True)
        routed, failed, TL, NV = run(outfile=f'routes_{k}.json', verbose=True, **variants[k])
        if failed: continue
        routed = refine(routed, variants[k]['order'], passes=4)
        json.dump(routed, open(f'routes_{k}.json', 'w'))
        TL = sum(math.hypot(s['a'][0] - s['b'][0], s['a'][1] - s['b'][1]) for r_ in routed.values() for s in r_['segs'])
        NV = sum(len(r_['vias']) for r_ in routed.values())
        print(k, 'total', round(TL), 'mm', NV, 'vias', flush=True)
        if best is None or TL + 12 * NV < best[0]: best = (TL + 12 * NV, k)
    print('best', best)
    if best:
        import shutil; shutil.copy(f'routes_{best[1]}.json', 'routes.json')
