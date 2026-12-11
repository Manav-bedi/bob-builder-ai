import os
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app


class AssistantHotfixTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {'BOB_LLM_PROVIDER': 'ollama', 'BOB_LLM_MODEL': 'test-local'})
        env.start()
        self.addCleanup(env.stop)
        self.client = TestClient(app)

    def ask(self, text, previous, fields, unsupported=()):
        with patch('app.services.assistant.call_model', return_value=(fields, list(unsupported))):
            response = self.client.post('/api/assistant', json={'text': text, 'previous': previous})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def test_reported_conversation_end_to_end(self):
        prompt = 'I have a 40 x 60 ft plot in Dehradun. I want 3 bedrooms, 2 bathrooms and my budget is 45 lakh.'
        result = self.ask(prompt, {}, {'width':40,'depth':60,'location':'Dehradun','bedrooms':3,'bathrooms':2,'budget':45}, ['parking','floors','mode','rate','draft_setback'])
        self.assertEqual(result['fields']['budget'], 4500000)
        self.assertEqual(result['unsupported'], [])
        self.assertIn('parking', result['missing'])
        result = self.ask('yes', result['draft'], {'parking':True,'budget':45,'mode':'budget'}, ['garden','vastu'])
        self.assertEqual(result['changes'], {'parking':True})
        self.assertEqual(result['fields']['budget'], 4500000)
        self.assertEqual(result['unsupported'], [])
        result = self.ask('2', result['draft'], {'floors':1}, ['mode'])
        self.assertFalse(result['ready'])
        self.assertIn('floors', result['issues'])
        self.assertIn('only one floor', result['question'])
        result = self.ask('1', result['draft'], {'floors':1,'bedrooms':1,'budget':1}, ['mode'])
        self.assertTrue(result['ready'])
        self.assertEqual(result['fields']['bedrooms'], 3)
        self.assertEqual(result['fields']['budget'], 4500000)
        plans = self.client.post('/api/generate', json=result['fields']).json()['alternatives']
        self.assertTrue(plans)
        self.assertEqual(plans[0]['estimate'], 2509200)
        self.assertTrue(all(p['within_budget'] for p in plans))

    def test_decimal_lakh_and_crore(self):
        for text, expected in [('32.5 lakh', 3250000), ('1.2 crore', 12000000), ('40 lacs', 4000000)]:
            with self.subTest(text=text):
                result = self.ask(text, {}, {'budget':1})
                self.assertEqual(result['fields']['budget'], expected)

    def test_genuinely_requested_unsupported_features(self):
        result = self.ask('I need a garden and Vastu', {}, {}, ['garden','vastu','balcony','mode'])
        self.assertEqual(set(result['unsupported']), {'garden','vastu'})

    def test_metric_model_conversion_preserved(self):
        result = self.ask('10 x 15 metres', {}, {'width':32.8084,'depth':49.2126})
        self.assertAlmostEqual(result['fields']['width'], 32.8084)
        self.assertAlmostEqual(result['fields']['depth'], 49.2126)
        self.assertEqual(result['unsupported'], [])

    def test_offline_budget(self):
        with patch.dict(os.environ, {'BOB_LLM_PROVIDER':'offline'}):
            result = self.client.post('/api/assistant', json={'text':'45 lakh','previous':{}}).json()
        self.assertEqual(result['fields']['budget'], 4500000)
        self.assertEqual(result['engine'], 'regex-nlp-v1')
