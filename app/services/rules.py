import json
from pathlib import Path
from math import sqrt
RULES = json.loads((Path(__file__).parents[1]/'data/demo_rules.json').read_text())

def footprint(req, corrected=False):
    s = req.draft_setback
    left = right = max(s,RULES['side']) if corrected else s
    rear = max(s,RULES['rear']) if corrected else s
    front = max(s,RULES['front'],RULES['parking_depth'] if req.parking else 0) if corrected else s
    w,d = req.width-left-right, req.depth-front-rear
    if w<=0 or d<=0: raise ValueError('Setbacks leave no buildable area.')
    if corrected:
        factor=min(1,sqrt(RULES['max_coverage']*req.width*req.depth/(w*d)))
        w,d=w*factor,d*factor
    return {'x':left,'y':front,'w':w,'d':d}

def check(req, f):
    values=[('SETBACK-FRONT',f['y'],RULES['front']),('SETBACK-REAR',req.depth-f['y']-f['d'],RULES['rear']),('SETBACK-LEFT',f['x'],RULES['side']),('SETBACK-RIGHT',req.width-f['x']-f['w'],RULES['side'])]
    if req.parking: values.append(('PARKING-DEPTH',f['y'],RULES['parking_depth']))
    out=[{'id':key,'actual':round(a,2),'limit':b,'unit':'ft','pass':a+1e-7>=b,'operator':'>='} for key,a,b in values]
    coverage=100*f['w']*f['d']/(req.width*req.depth)
    out.append({'id':'COVERAGE','actual':round(coverage,2),'limit':100*RULES['max_coverage'],'unit':'%','pass':coverage<=100*RULES['max_coverage']+1e-7,'operator':'<='})
    return out
