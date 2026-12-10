import unittest
from fastapi.testclient import TestClient
from app.main import app
from app.models import Requirements
from app.services.planner import plan, SPECS

class PhaseOneTests(unittest.TestCase):
    def setUp(self): self.client=TestClient(app)
    def test_health_and_dashboard(self):
        self.assertEqual(self.client.get('/api/health').json()['version'],'0.1.0')
        self.assertEqual(self.client.get('/').status_code,200)
        self.assertEqual(self.client.get('/app.js').status_code,200)
    def test_parse(self):
        r=self.client.post('/api/parse',json={'text':'30 x 50 ft in Rishikesh, two bedrooms, 1 bathroom, parking, 30 lakh'}).json()['fields']
        self.assertEqual(r,{'width':30,'depth':50,'bedrooms':2,'bathrooms':1,'parking':True,'budget':3000000,'location':'Rishikesh'})
    def test_negated_parking(self):
        self.assertFalse(self.client.post('/api/parse',json={'text':'No car parking'}).json()['fields']['parking'])
    def test_generate_and_correct(self):
        r=self.client.post('/api/generate',json={'parking':True}).json()
        self.assertEqual(r['status'],'generated');self.assertEqual(len(r['alternatives']),3)
        self.assertTrue(any(not x['pass'] for x in r['draft_checks']))
        self.assertTrue(all(x['pass'] for x in r['checks']))
        self.assertEqual(r['alternatives'][0]['estimate'],1339200)
    def test_geometry(self):
        r=plan(Requirements(parking=True)); f=r['corrected']
        for p in r['alternatives']:
            rooms=p['rooms']; all_spaces=rooms+[p['corridor']]
            self.assertEqual(len(rooms),5)
            for a in all_spaces:
                self.assertGreaterEqual(a['x'],f['x']-1e-7);self.assertGreaterEqual(a['y'],f['y']-1e-7)
                self.assertLessEqual(a['x']+a['w'],f['x']+f['w']+1e-7);self.assertLessEqual(a['y']+a['d'],f['y']+f['d']+1e-7)
                if 'kind' in a:
                    w,d,area=SPECS[a['kind']];self.assertGreaterEqual(a['w'],w-1e-7);self.assertGreaterEqual(a['d'],d-1e-7);self.assertGreaterEqual(a['area'],area-1e-7)
            for i,a in enumerate(all_spaces):
                for b in all_spaces[i+1:]:
                    overlap_x=min(a['x']+a['w'],b['x']+b['w'])-max(a['x'],b['x'])
                    overlap_y=min(a['y']+a['d'],b['y']+b['d'])-max(a['y'],b['y'])
                    self.assertFalse(overlap_x>1e-7 and overlap_y>1e-7)
            self.assertAlmostEqual(sum(a['w']*a['d'] for a in all_spaces),f['w']*f['d'])
    def test_budget(self):
        base=plan(Requirements(parking=True));small=plan(Requirements(parking=True,mode='budget'))
        self.assertLess(small['alternatives'][0]['estimate'],base['alternatives'][0]['estimate'])
    def test_infeasible(self):
        r=plan(Requirements(width=20,depth=25,bedrooms=4,bathrooms=3));self.assertEqual(r['alternatives'],[]);self.assertEqual(r['status'],'infeasible')
    def test_invalid(self):
        for body in ({'width':0},{'floors':2},{'bedrooms':0},{'location':' '}):self.assertEqual(self.client.post('/api/generate',json=body).status_code,422)
    def test_coverage(self):
        r=plan(Requirements());self.assertAlmostEqual(r['alternatives'][0]['area'],975);self.assertTrue(all(c['pass'] for c in r['checks']))
    def test_deterministic(self): self.assertEqual(plan(Requirements()),plan(Requirements()))

if __name__=='__main__': unittest.main()
