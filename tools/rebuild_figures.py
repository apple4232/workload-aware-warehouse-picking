"""Rebuild the submission figure from saved summaries; no simulation is run.

Optional authoring dependency: reportlab. Core project code has no such dependency.
"""
from pathlib import Path
import json
from reportlab.graphics.shapes import Drawing, String
from reportlab.graphics.charts.barcharts import HorizontalBarChart
from reportlab.graphics import renderSVG
from reportlab.lib.colors import HexColor

ROOT=Path(__file__).resolve().parents[1]
summary=json.loads((ROOT/'results/two-stage-fresh/summary.json').read_text(encoding='utf-8'))
methods=('nn+2opt','nn+2opt+reinsert','nn+2opt+reinsert-twice','nn+2opt+reinsert+segment-dp')
baseline=summary[methods[0]]['mean_distance_m']
values=[baseline-summary[m]['mean_distance_m'] for m in methods]
d=Drawing(900,400)
d.add(String(30,365,'Large tasks: mean route distance saved versus NN + 2-opt',fontName='Helvetica-Bold',fontSize=17,fillColor=HexColor('#14243f')))
d.add(String(30,340,'1,350 paired tasks; whole-route distance; no failed runs in this dataset',fontName='Helvetica',fontSize=11,fillColor=HexColor('#4a566a')))
c=HorizontalBarChart();c.x=285;c.y=90;c.width=510;c.height=210
c.data=[values]
c.categoryAxis.categoryNames=['NN + 2-opt','+ reinsertion once','+ reinsertion twice','+ reinsertion then Segment DP']
c.categoryAxis.labels.fontName='Helvetica';c.categoryAxis.labels.fontSize=11
c.categoryAxis.labels.boxAnchor='e';c.categoryAxis.labels.dx=-8
c.valueAxis.valueMin=0;c.valueAxis.valueMax=2;c.valueAxis.valueStep=.5
c.valueAxis.labels.fontSize=10
c.bars[0].fillColor=HexColor('#2c6182');c.bars[0].strokeColor=None
d.add(c)
for i,value in enumerate(values):
    d.add(String(c.x+c.width*value/2+9,c.y+(i+.5)*c.height/4-4,f'{value:.3f} m',fontName='Helvetica',fontSize=11))
d.add(String(540,50,'Mean distance saved (m)',fontName='Helvetica',fontSize=12,textAnchor='middle'))
d.add(String(30,20,'Source: results/two-stage-fresh/summary.json. Historical macOS measurement; see README for timing costs.',fontName='Helvetica',fontSize=9,fillColor=HexColor('#4a566a')))
out=ROOT/'assets/two-stage-distance.svg';renderSVG.drawToFile(d,str(out))
print(out)
