"""Shared conceptual geometry for SVG and projected 3D. Feet, origin at road/front.
Walls are centerlines; furniture is indicative, not clearance-validated.
"""
def enrich(plan,req):
    f=plan['footprint']; c=plan['corridor']; walls=[]; openings=[]; furniture=[]
    def wall(x1,y1,x2,y2,opening=None):
        walls.append({'x1':x1,'y1':y1,'x2':x2,'y2':y2,'opening':opening})
        if opening:
            openings.append(dict(opening,x=x1+(x2-x1)*opening['center'],y=y1+(y2-y1)*opening['center'],axis='x' if y1==y2 else 'y'))
    for room in plan['rooms']:
        x,y,w,d=(room[k] for k in ('x','y','w','d')); left=x<c['x']; inner=x+w if left else x; outer=x if left else x+w
        door={'kind':'door','width':min(3,d*.55),'center':.5,'room':room['name']}
        window={'kind':'window','width':min(4,d*.55),'center':.5,'room':room['name']}
        wall(inner,y,inner,y+d,door); wall(outer,y,outer,y+d,window)
        wall(x,y,x+w,y)
        if abs(y+d-f['y']-f['d'])<1e-6: wall(x,y+d,x+w,y+d)
        # Furniture positioned toward the exterior, leaving the central doorway area clear.
        specs={'Bedroom':[('Bed',.55,.48,.12,.08,1.8),('Wardrobe',.28,.18,.08,.78,5.5)],'Living':[('Sofa',.27,.60,.08,.12,2.6),('Coffee table',.25,.26,.42,.12,1.5)],'Kitchen':[('Counter',.22,.75,.06,.12,3)],'Bathroom':[('Shower',.40,.35,.06,.08,.3),('WC',.22,.22,.12,.72,1.5)]}
        for name,fw,fd,fx,fy,h in specs[room['kind']]:
            furniture.append({'name':name,'room':room['name'],'x':x+(fx if left else 1-fx-fw)*w,'y':y+fy*d,'w':fw*w,'d':fd*d,'h':h})
    wall(c['x'],c['y'],c['x']+c['w'],c['y'],{'kind':'door','width':min(3.2,c['w']*.85),'center':.5,'room':'Entrance'})
    wall(c['x'],c['y']+c['d'],c['x']+c['w'],c['y']+c['d'])
    plan['geometry']={'walls':walls,'openings':openings,'furniture':furniture,'parking':{'x':0,'y':0,'w':RULES_PARK_WIDTH,'d':RULES_PARK_DEPTH} if req.parking else None}
    plan['metrics']={'room_area':round(sum(r['area'] for r in plan['rooms']),2),'circulation_percent':round(100*c['w']*c['d']/plan['area'],2),'windows':sum(o['kind']=='window' for o in openings),'doors':sum(o['kind']=='door' for o in openings)}

from .rules import RULES
RULES_PARK_WIDTH=RULES['parking_width']; RULES_PARK_DEPTH=RULES['parking_depth']
