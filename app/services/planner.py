from itertools import permutations
from .rules import RULES, footprint, check
from .geometry import enrich

# Illustrative design minima, not official architectural standards.
SPECS={'Living':(9,10,100),'Kitchen':(7,7,65),'Bedroom':(8,9,90),'Bathroom':(5,5,30)}
WEIGHTS={'Living':3,'Kitchen':1.5,'Bedroom':2,'Bathroom':0.5}

def kind(name): return name.split(' ')[0]

def generate_candidates(req,f):
    types=('Living','Kitchen')+('Bedroom',)*req.bedrooms+('Bathroom',)*req.bathrooms
    cw=RULES['corridor_width']; available=f['w']-cw
    if available<=0: return [],0
    candidates=[]; explored=0
    for order in sorted(set(permutations(types))):
        for cut in range(1,len(order)):
            groups=(order[:cut],order[cut:])
            # Search asymmetric wings as well as the original symmetric layout.
            for ratio in (.4,.45,.5,.55,.6):
                explored+=1
                widths=(available*ratio,available*(1-ratio)); rooms=[]; counters={}
                for side,(group,wing) in enumerate(zip(groups,widths)):
                    needed=[max(SPECS[t][1],SPECS[t][2]/wing) for t in group]
                    if any(wing<SPECS[t][0] for t in group) or sum(needed)>f['d']+1e-7: break
                    extra=max(0,f['d']-sum(needed)); total=sum(WEIGHTS[t] for t in group)
                    y=f['y']; x=f['x'] if side==0 else f['x']+widths[0]+cw
                    for t,length in zip(group,needed):
                        d=length+extra*WEIGHTS[t]/total
                        counters[t]=counters.get(t,0)+1
                        name=t if t in ('Living','Kitchen') else f'{t} {counters[t]}'
                        rooms.append({'name':name,'kind':t,'x':x,'y':y,'w':wing,'d':d,'area':wing*d,'door':{'x':x+wing if side==0 else x,'y':y+d/2}})
                        y+=d
                else:
                    living=next(r for r in rooms if r['kind']=='Living'); kitchen=next(r for r in rooms if r['kind']=='Kitchen')
                    center=lambda r:r['y']+r['d']/2
                    entry=(living['y']-f['y'])*1.5
                    adjacency=abs(center(living)-center(kitchen))*.55
                    baths=[r for r in rooms if r['kind']=='Bathroom']
                    access=sum(min(abs(center(b)-center(a)) for a in baths)*.3 for b in rooms if b['kind']=='Bedroom')
                    # Penalize elongated rooms, not just adjacency distances.
                    proportion=sum(max(0,max(r['w']/r['d'],r['d']/r['w'])-1.7)*4 for r in rooms)
                    score=max(0,100-entry-adjacency-access-proportion)
                    candidates.append({'rooms':rooms,'corridor':{'x':f['x']+widths[0],'y':f['y'],'w':cw,'d':f['d']},'score':round(score,2),'penalties':{'Entry distance':round(entry,2),'Living / kitchen separation':round(adjacency,2),'Bedroom / bath separation':round(access,2),'Room proportions':round(proportion,2)},'signature':groups,'wing_ratio':ratio})
    candidates.sort(key=lambda c:(-c['score'],c['signature'],c['wing_ratio']))
    chosen=[]; signatures=set()
    for c in candidates:
        key=tuple(sorted(c['signature']))
        if key in signatures: continue
        signatures.add(key); c.pop('signature'); c['id']=f'PLAN-{len(chosen)+1:02d}'; chosen.append(c)
        if len(chosen)==3: break
    return chosen,explored

def plan(req):
    draft=footprint(req); before=check(req,draft); fixed=footprint(req,True)
    variants=[fixed]
    if req.mode=='budget': variants=[dict(fixed,w=fixed['w']*s,d=fixed['d']*s) for s in (.75,.85,.95,1)]
    explored=0; candidates=[]; selected=fixed
    for f in variants:
        results,n=generate_candidates(req,f); explored+=n
        if results: selected=f; candidates=results; break
    area=selected['w']*selected['d']; cost=area*req.rate
    for c in candidates:
        c.update(footprint=selected,area=round(area,2),estimate=round(cost,2),within_budget=cost<=req.budget)
        enrich(c,req)
    return {'requirements':req.model_dump(),'ruleset':RULES,'draft':draft,'draft_checks':before,'corrected':selected,'checks':check(req,selected),'alternatives':candidates,'searched':explored,'status':'generated' if candidates else 'infeasible','estimate_assumptions':'Built-up envelope area × user-entered illustrative rate. No material take-off, structural design, taxes or separate cost breakdown.','message':'Conceptual candidates generated.' if candidates else 'No feasible arrangement found by this layout family. Try a larger plot or fewer rooms. This does not prove architectural infeasibility.'}
