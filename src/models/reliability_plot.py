"""Render aggregate tables without touching scores."""
from pathlib import Path

tables={}
for line in Path('reports/phase_5b3_tables.md').read_text().splitlines():
    if line.startswith('## '):
        rows=tables[line[3:]]=[]
        header=None
    elif line.startswith('|') and not line.startswith('|---'):
        cells=line.strip('|').split('|')
        if header is None:header=cells
        elif cells[0]=='emerging':rows.append(dict(zip(header,cells)))


def label(x,y,s,size=14):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}">{s}</text>')


def line(x,y,u,v,color='#ccd5de',width=1):
    svg.append(f'<path d="M{x} {y} L{u} {v}" stroke="{color}" stroke-width="{width}"/>')


colors={'raw':'#254c88','offset':'#00856b','platt':'#b8491b'}
models=['M1freq','M3','M5','M20','M22']
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="2000" font-family="Arial" fill="#19324b"><rect width="100%" height="100%" fill="white"/>']
label(30,36,'Emerging monitoring   /   observed vs predicted probability',26)
label(30,65,'Equal company weight   |   July 2017 to December 2018   |   95% firm intervals   |   hollow points below 30 firms')
for i,n in enumerate(models):
    for j,(m,color) in enumerate(colors.items()):
        x,y=55+390*j,332+332*i
        label(x,y-230,n+'   /   '+m,18)
        if i==0 and j==2:
            label(x,y-110,'Constant score, no slope available')
            continue
        line(x,y,x+200,y-200,'#8194ab')
        for k in range(3):
            line(x,y-100*k,x+200,y-100*k)
            label(x-35,y-100*k+4,str(k*50)+'%',11)
            label(x+100*k,y+18,str(k*50)+'%',11)
        label(x+217,y-198,'Bin    rows / firms',12)
        for r in tables['Reliability']:
            if (r['Model'],r['Map'],r['Weight'],r['Bins'])!=(n,m,'firm','fixed'):continue
            k=int(r['Bin'])
            a=x+200*float(r['Mean'])
            b=y-200*float(r['Event'])
            line(a,y-200*float(r['FirmLo']),a,y-200*float(r['FirmHi']),color,2)
            fill=color if r['Flag']=='ok' else 'white'
            svg.append(f'<circle cx="{a}" cy="{b}" r="4" fill="{fill}" stroke="{color}"/>')
            label(x+217,y-175+k*17,f"{k*10}%   {r['N']} / {r['Firms']}",12)
            line(x+10+k*20,y+63,x+10+k*20,y+63-40*int(r['N'])/664,color,16)
label(32,1750,'Lower panels show observation share per tenth. Bin labels give the lower endpoint. Diagonal indicates perfect calibration.',15)
label(32,1780,'Read intervals alongside month-block sensitivity in the tables. The evaluation period has informed prior research.',15)
Path('reports/figures/5b3_reliability.svg').write_text('\n'.join(svg+['</svg>']))

svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1100" font-family="Arial" fill="#19324b"><rect width="100%" height="100%" fill="white"/>']
label(35,35,'Emerging monitoring   /   equal-company Brier and threshold screening',25)
label(35,65,'Blue raw     Green offset     Orange Platt     |     Brier scale 0 to 0.4     |     Screening scale 0 to 100%')
for j,s in enumerate(['Pooled','Jul-Dec 2017','2018','Precision','Recall']):
    label(105+218*j,110,s,17)
for i,n in enumerate(models):
    y=150+185*i
    label(15,y,n,16)
    for h,(m,color) in enumerate(colors.items()):
        for j,t in enumerate(['pool','2017','2018']):
            x=105+218*j
            for r in tables['Probability']:
                if (r['Weight'],r['Model'],r['Map'],r['Period'])==('firm',n,m,t):
                    b=float(r['Brier'])
                    line(x,y+35*h,x+350*b,y+35*h,color,13)
                    label(x+143,y+35*h+4,f'{b:.3f}',12)
        for j,s in enumerate(['Precision','Recall']):
            x=759+218*j
            for k in range(4):
                if h==0:label(x+k*45,y+115,str(50+k*10),12)
                for r in tables['Thresholds']:
                    if (r['Model'],r['Map'],float(r['Cut']))==(n,m,.5+k/10):
                        a=x+k*45+h*9
                        line(a,y+95,a,y+95-110*float(r[s]),color,7)
label(35,1060,'Thresholds in percent. Empty selections have no bar. Screening counts individual company-months.',15)
Path('reports/figures/5b3_comparison.svg').write_text('\n'.join(svg+['</svg>']))
