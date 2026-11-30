import os
K="#111111"; BR="#a8480c"
def svg(body): return f'<svg xmlns="http://www.w3.org/2000/svg" width="2000" height="1000" viewBox="0 0 2000 1000" fill="none" stroke-linecap="round" stroke-linejoin="round"><g transform="translate(1000 500) scale(1.35) translate(-1000 -525)">{body}</g></svg>'
def m(x): return 2000-x
def brow(a,b,c,d,e,f,w=24):
    a,c,e=[x+80 if x<1000 else x-80 for x in (a,c,e)]; b,d,f=b+50,d+50,f+50
    return f'<path d="M {a} {b} Q {c} {d} {e} {f}" stroke="{K}" stroke-width="{w}"/>'
def brows(a,b,c,d,e,f): return brow(a,b,c,d,e,f)+brow(m(a),b,m(c),d,m(e),f)
def eye(cx,cy,hx=17,hy=-19):
    cx=856 if cx<1000 else 1144; cy+=35
    return f'<circle cx="{cx}" cy="{cy}" r="51" fill="{K}"/><circle cx="{cx+hx}" cy="{cy+hy}" r="14" fill="#fff"/>'
cheeks=f'<path d="M 690 520 Q 672 550 694 582" stroke="{BR}" stroke-width="12"/><path d="M 1310 520 Q 1328 550 1306 582" stroke="{BR}" stroke-width="12"/>'
F={}
mouth="M 720 560 Q 1000 640 1280 540 Q 1240 800 1000 812 Q 760 800 720 560 Z"
F["feliz"]=brows(700,300,765,238,840,290)+eye(770,420)+eye(1230,420)+cheeks+f'''
<clipPath id="c"><path d="{mouth}"/></clipPath><path d="{mouth}" fill="{K}"/>
<g clip-path="url(#c)"><path d="M 700 540 Q 1000 640 1300 520 L 1275 615 Q 1000 705 730 630 Z" fill="#fff"/><ellipse cx="1010" cy="810" rx="160" ry="62" fill="#d0282e"/></g>
<path d="{mouth}" stroke="{K}" stroke-width="16"/>'''
grin="M 690 540 Q 1000 600 1310 540 Q 1290 822 1000 832 Q 710 822 690 540 Z"
F["risa"]=brows(690,330,770,250,850,310)+f'<path d="M 798 477 Q 856 407 914 477" stroke="{K}" stroke-width="24"/><path d="M 1086 477 Q 1144 407 1202 477" stroke="{K}" stroke-width="24"/>'+cheeks+f'<path d="{grin}" fill="#fff" stroke="{K}" stroke-width="20"/>'
F["pensando"]=brow(700,270,770,205,840,258)+brow(1160,335,1230,318,1300,312)+eye(770,405,18,-24)+eye(1230,405,18,-24)+f'<path d="M 890 690 Q 1010 712 1125 640" stroke="{K}" stroke-width="24"/>'
F["guino"]=brows(700,300,765,238,840,290)+eye(770,420)+f'<path d="M 1086 477 Q 1144 407 1202 477" stroke="{K}" stroke-width="24"/>'+cheeks+f'<path d="M 750 600 Q 1000 770 1250 600" stroke="{K}" stroke-width="24"/>'
for n,b in F.items(): open(f"caras/{n}.svg","w").write(svg(b))
