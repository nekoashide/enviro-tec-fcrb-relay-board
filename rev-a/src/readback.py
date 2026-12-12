import sys, warnings
warnings.filterwarnings('ignore')
from gerbonara import LayerStack
st = LayerStack.open('out/fab')
n = 0
for (side, use), layer in st.graphic_layers.items():
    print(' ', side, use, len(layer.objects), 'objects'); n += 1
print('drill files:', [(('plated' if getattr(d, 'is_plated', None) else 'unplated'), len(d.objects)) for d in st.drill_layers])
for side in ('top', 'bottom'):
    open(f'out/gerber_{side}.svg', 'w').write(str(st.to_pretty_svg(side=side)))
print('layers recognised:', n)
