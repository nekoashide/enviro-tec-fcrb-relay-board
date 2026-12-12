import json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Patch
from design import *
from drc import pad_geom, seg_geom
routes = json.load(open('routes.json')); SILK = json.load(open('silk.json'))['silk']
fig, ax = plt.subplots(figsize=(13.5, 14.2), dpi=150)
ax.add_patch(Rectangle((0, 0), W, H, fc='#f4f1ea', ec='#333', lw=1.2))
def poly(g, **kw):
    xs, ys = g.exterior.xy; ax.fill(xs, ys, **kw)
CB_HV, CB_LV, CF_LV = '#c62828', '#2f6fb5', '#2e9a63'; CF_HV = '#e07a1f'
for net, r in routes.items():
    for s in r['segs']:
        if s['layer'] == 'B': poly(seg_geom(s), fc=CB_HV if net in HV else CB_LV, alpha=0.85, lw=0, zorder=2)
for net, r in routes.items():
    for s in r['segs']:
        if s['layer'] == 'F': poly(seg_geom(s), fc=CF_HV if net in HV else CF_LV, alpha=0.85, lw=0, zorder=3)
    for v in r['vias']: ax.add_patch(Circle((v['x'], v['y']), VIA_D / 2, fc='#555', ec='w', lw=0.4, zorder=5))
for (x1, y1, x2, y2, w) in SILK: ax.plot([x1, x2], [y1, y2], c='#8a8a8a', lw=0.55, zorder=4, solid_capstyle='round')
for p in PADS:
    poly(pad_geom(p), fc='#ffb74d' if p['hv'] else '#d9c36a', ec='#333', lw=0.35, zorder=6)
    ax.add_patch(Circle((p['x'], p['y']), p['drill'] / 2, fc='white', ec='#333', lw=0.3, zorder=7))
    if p['net'] and not p['ref'].startswith(('P', 'TS')):
        ax.text(p['x'], p['y'] + p['sy'] / 2 + 0.25, p['net'], color='#111', fontsize=3.6, ha='center', va='top', zorder=8)
for hx, hy in HOLES: ax.add_patch(Circle((hx, hy), HOLE_D / 2, fc='white', ec='#333', lw=0.8, zorder=6))
for hx, hy, hd in PINHOLES: ax.add_patch(Circle((hx, hy), hd / 2, fc='white', ec='#333', lw=0.6, zorder=6))
ax.legend(handles=[Patch(fc=CB_HV, label='line voltage, solder side'), Patch(fc=CF_HV, label='line voltage, component side'), Patch(fc=CB_LV, label='24 V, solder side'),
                   Patch(fc=CF_LV, label='24 V, component side'), Patch(fc='#ffb74d', ec='#333', label='line-voltage pad'),
                   Patch(fc='#d9c36a', ec='#333', label='24 V pad')],
          loc='upper center', bbox_to_anchor=(0.5, -0.005), ncol=3, fontsize=8, frameon=False)
ax.set_title('Fan coil relay board rev C, both copper layers seen from the component side  (152.4 x 152.4 mm, 1 oz copper)', fontsize=10.5, pad=8)
ax.set_xlim(-1.5, W + 1.5); ax.set_ylim(H + 1.5, -1.5); ax.set_aspect('equal'); ax.axis('off')
fig.savefig('out/layout_xray.png', bbox_inches='tight', pad_inches=0.12)
