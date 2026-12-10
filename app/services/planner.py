from itertools import permutations
from .rules import RULES, footprint, check

# Illustrative minimum dimensions, NOT architectural or statutory standards.
SPECS={'Living':(9,10,100),'Kitchen':(7,7,65),'Bedroom':(8,9,90),'Bathroom':(5,5,30)}

def kind(name): return name.split(' ')[0]

def generate_candidates(req,f):
    names=['Living','Kitchen']+[f'Bedroom {i+1}' for i in range(req.bedrooms)]+[f'Bathroom {i+1}' for i in range(req.bathrooms)]
    cw=RULES['corridor_width']; wing=(f['w']-cw)/2
    if wing<=0: return [],0
    # Bedrooms and bathrooms of the same type are interchangeable in this baseline.
    # Search unique room-type sequences; assign labels only after a candidate is built.
    types=tuple(kind(n) for n in names)
    orderings=sorted(set(permutations(types)))
    candidates=[]; explored=0
    for order in orderings:
        for cut in range(1,len(order)):
            explored+=1
            groups=[order[:cut],order[cut:]]
            rooms=[]; valid=True; counters={}; penalty=0
            for side,group in enumerate(groups):
                needed=[max(SPECS[t][1],SPECS[t][2]/wing) for t in group]
                if any(wing<SPECS[t][0] for t in group) or sum(needed)>f['d']+1e-7:
                    valid=False; break
                extra=(f['d']-sum(needed))/len(group)
                y=f['y']; x=f['x']+side*(wing+cw)
                for t,length in zip(group,needed):
                    d=length+extra
                    counters[t]=counters.get(t,0)+1
                    name=t if t in ('Living','Kitchen') else f'{t} {counters[t]}'
                    rooms.append({'name':name,'kind':t,'x':x,'y':y,'w':wing,'d':d,'area':wing*d,'door':{'x':x+wing if side==0 else x,'y':y+d/2}})
                    y+=d
            if not valid: continue
            living=next(r for r in rooms if r['kind']=='Living'); kitchen=next(r for r in rooms if r['kind']=='Kitchen')
            penalty=(living['y']-f['y'])*1.5+abs(living['y']+living['d']/2-kitchen['y']-kitchen['d']/2)*.55
            bedrooms=[r for r in rooms if r['kind']=='Bedroom']
            baths=[r for r in rooms if r['kind']=='Bathroom']
            for b in bedrooms: penalty+=min(abs(b['door']['y']-a['door']['y']) for a in baths)*.3
            score=max(0,100-penalty)
            signature=tuple(groups)
            corridor={'x':f['x']+wing,'y':f['y'],'w':cw,'d':f['d']}
            candidates.append({'rooms':rooms,'corridor':corridor,'score':round(score,2),'signature':signature})
    candidates.sort(key=lambda c:(-c['score'],c['signature']))
    # Keep a best candidate and a materially different one (not just mirrored).
    chosen=[]; signatures=set()
    for c in candidates:
        key=tuple(sorted(c['signature']))
        if key in signatures: continue
        signatures.add(key); c.pop('signature'); c['id']=f'PLAN-{len(chosen)+1:02d}'; chosen.append(c)
        if len(chosen)==3: break
    return chosen,explored

def plan(req):
    # A draft is checked, then the corrected envelope is checked again.
    draft=footprint(req); before=check(req,draft); fixed=footprint(req,True); after=check(req,fixed)
    # Budget mode also tests smaller envelopes; geometry is always rechecked.
    variants=[fixed]
    if req.mode=='budget':
        variants=[dict(fixed,w=fixed['w']*s,d=fixed['d']*s) for s in (.75,.85,.95,1)]
    explored=0; candidates=[]; selected=fixed
    for f in variants:
        results,n=generate_candidates(req,f); explored+=n
        if results:
            selected=f; candidates=results; break
    area=selected['w']*selected['d']; cost=area*req.rate
    for c in candidates:
        c.update(footprint=selected,area=round(area,2),estimate=round(cost,2),within_budget=cost<=req.budget)
    return {'requirements':req.model_dump(),'ruleset':RULES,'draft':draft,'draft_checks':before,'corrected':selected,'checks':check(req,selected),'alternatives':candidates,'searched':explored,'status':'generated' if candidates else 'infeasible','estimate_assumptions':'Built-up envelope area × user-entered illustrative rate. No material take-off, structural design, taxes or separate cost breakdown.','message': 'Conceptual candidates generated.' if candidates else 'No feasible arrangement found by this baseline. Try a larger plot or fewer rooms. This does not prove architectural infeasibility.'}
