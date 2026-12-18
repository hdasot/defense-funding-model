"""Validation-only calibration and coverage figures."""
from .content_eval import *


def run():
    dest=directory()
    a=json.loads((dest/'eval0.json').read_text())
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="600"><rect width="100%" height="100%" fill="#f5f8fb"/>']
    def text(x,y,s,color='#17324b',size=15):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="Segoe UI, sans-serif" font-size="{size}">{s}</text>')
    text(40,47,'Emerging recipients   /   Retrospective development validation, 2017–18',size=24)
    text(40,88,'First eligible  •  Observed vs predicted',size=19)
    text(560,88,'Monthly precision vs distinct firm coverage',size=19)
    for x in (74,592):
        for n in range(6):
            y=455-n*64
            svg.append(f'<path d="M{x} {y}h396" stroke="#d0dce7"/>')
            text(x-43,y+5,str(n*20)+'%')
            text(x+n*79,480,str(n*(20 if x==74 else 3))+'%')
    svg.append('<path d="M74 455L470 135" stroke="#71879a" stroke-dasharray="6 6"/>')
    for i,(name,color) in enumerate([('M5','#153f80'),('M8','#00795f'),('M10','#b84223'),('M11','#7942ab')]):
        text(60+i*108,531,name,color,18)
        for count,p,y,_ in a[name]['groups']['primary']['curve']:
            svg.append(f'<circle cx="{74+p*396}" cy="{455-y*320}" r="{2+count**.5/3}" fill="{color}" opacity=".78"/>')
        s=json.loads((dest/(name+'-policy.json')).read_text())
        for k in ['monthly','once']:
            row=s['emerging_'+k]
            x=592+row[5]*396/.15
            y=455-row[6]*320
            fill=color if k=='once' else 'white'
            svg.append(f'<circle cx="{x}" cy="{y}" r="6" stroke="{color}" stroke-width="2" fill="{fill}"/>')
    text(40,570,'Larger dots represent more firms per probability bin.')
    text(560,531,'Hollow = monthly    •    Solid = once per company')
    text(560,570,'Coverage denominator = 529 emerging companies.')
    Path('reports/figures/research_validation.svg').write_text(''.join(svg)+'</svg>',encoding='utf8')


if __name__=='__main__':
    run()
