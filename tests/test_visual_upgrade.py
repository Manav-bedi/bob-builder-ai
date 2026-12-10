import unittest
from math import hypot
from app.models import Requirements
from app.services.planner import plan
from app.main import app
from fastapi.testclient import TestClient

class VisualUpgradeTests(unittest.TestCase):
    def setUp(self): self.r=plan(Requirements(parking=True)); self.p=self.r['alternatives'][0]
    def test_expanded_search(self):
        self.assertEqual(self.r['searched'],1200)
        self.assertEqual(len(self.r['alternatives']),3)
        scores=[p['score'] for p in self.r['alternatives']]
        self.assertEqual(scores,sorted(scores,reverse=True))
    def test_openings(self):
        g=self.p['geometry']; openings=g['openings']
        self.assertEqual(len([o for o in openings if o['kind']=='door']),6)
        self.assertEqual(len([o for o in openings if o['kind']=='window']),5)
        for w in g['walls']:
            if w['opening']: self.assertLess(w['opening']['width'],hypot(w['x2']-w['x1'],w['y2']-w['y1']))
        for r in self.p['rooms']:
            o=next(o for o in openings if o['room']==r['name'] and o['kind']=='door')
            self.assertAlmostEqual(o['x'],r['door']['x']); self.assertAlmostEqual(o['y'],r['door']['y'])
    def test_furniture_containment(self):
        rooms={r['name']:r for r in self.p['rooms']}
        for a in self.p['geometry']['furniture']:
            r=rooms[a['room']]
            self.assertGreaterEqual(a['x'],r['x']); self.assertGreaterEqual(a['y'],r['y'])
            self.assertLessEqual(a['x']+a['w'],r['x']+r['w']+1e-7); self.assertLessEqual(a['y']+a['d'],r['y']+r['d']+1e-7)
    def test_score_explanation(self):
        for a in self.r['alternatives']:
            self.assertAlmostEqual(a['score'],max(0,100-sum(a['penalties'].values())),delta=.03)
    def test_varied_requirements(self):
        for req in [Requirements(width=40,depth=60,bedrooms=3,bathrooms=2,parking=True),Requirements(width=50,depth=70,bedrooms=4,bathrooms=3,mode='budget')]:
            r=plan(req); self.assertTrue(r['alternatives']); self.assertTrue(all(c['pass'] for c in r['checks']))
            for p in r['alternatives']:
                self.assertEqual(len(p['rooms']),req.bedrooms+req.bathrooms+2)
                self.assertAlmostEqual(sum(a['area'] for a in p['rooms'])+p['corridor']['w']*p['corridor']['d'],p['area'],delta=.01)
    def test_static_viewer(self):
        c=TestClient(app); self.assertEqual(c.get('/viewer.js').status_code,200)
        self.assertIn('export-svg',c.get('/').text)
