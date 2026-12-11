import json
import os
import unittest
from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
from app.main import app

class AssistantTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {'BOB_LLM_PROVIDER':'offline'}, clear=False)
        self.env.start(); self.addCleanup(self.env.stop)
        self.client = TestClient(app)
    def ask(self, text, previous=None):
        r=self.client.post('/api/assistant', json={'text':text,'previous':previous or {}})
        self.assertEqual(r.status_code,200,r.text); return r.json()
    def test_no_invented_defaults(self):
        r=self.ask('I want two bedrooms')
        self.assertEqual(r['fields'],{'bedrooms':2}); self.assertFalse(r['ready']); self.assertIn('width',r['missing'])
    def test_followup_and_generate(self):
        r=self.ask('40 x 60 ft in Dehradun, 3 bedrooms, 2 bathrooms, 45 lakh')
        self.assertIn('parking',r['missing'])
        r=self.ask('yes',r['draft']); self.assertTrue(r['fields']['parking'])
        r=self.ask('one',r['draft']); self.assertTrue(r['ready']); self.assertEqual(r['fields']['floors'],1)
        response=self.client.post('/api/generate',json=r['fields']); self.assertEqual(response.status_code,200); self.assertTrue(response.json()['alternatives'])
    def test_invalid_then_correct(self):
        r=self.ask('30 x 50 ft in Rishikesh, 2 bedrooms, 1 bathroom, parking, 30 lakh, 2 floors')
        self.assertIn('floors',r['issues']); self.assertFalse(r['ready']); self.assertNotIn('floors',r['fields'])
        r=self.ask('single floor',r['draft']); self.assertTrue(r['ready'])
    def test_edit_previous(self):
        r=self.ask('remove parking',{'parking':True,'bedrooms':2}); self.assertFalse(r['fields']['parking']); self.assertEqual(r['fields']['bedrooms'],2)
    def test_unsupported(self):
        self.assertTrue(self.ask('I want a garden and vastu')['unsupported'])
    def test_missing_key(self):
        with patch.dict(os.environ,{'BOB_LLM_PROVIDER':'openai','OPENAI_API_KEY':''}):
            r=self.ask('2 bedrooms'); self.assertEqual(r['engine'],'regex-nlp-v1'); self.assertTrue(r['fallback_reason'])
    def test_openai_adapter(self):
        with patch.dict(os.environ,{'BOB_LLM_PROVIDER':'openai','OPENAI_API_KEY':'fake-test-only','BOB_LLM_MODEL':'test-model'}), patch('app.services.assistant.httpx.post') as post:
            post.return_value=httpx.Response(200,json={'choices':[{'message':{'content':json.dumps({'fields':{'location':'Pune','bedrooms':3,'admin':True},'unsupported':['terrace']})}}]},request=httpx.Request('POST','https://api.openai.com/v1/chat/completions'))
            r=self.ask('Pune, three bedrooms and a terrace'); self.assertEqual(r['engine'],'openai:test-model'); self.assertEqual(r['fields'],{'location':'Pune','bedrooms':3}); self.assertEqual(r['unsupported'],['terrace']); self.assertNotIn('fake-test-only',json.dumps(r))
            self.assertEqual(post.call_args.kwargs['json']['response_format'],{'type':'json_object'})
    def test_ollama_adapter(self):
        with patch.dict(os.environ,{'BOB_LLM_PROVIDER':'ollama','BOB_LLM_MODEL':'test-local'}), patch('app.services.assistant.httpx.post') as post:
            post.return_value=httpx.Response(200,json={'message':{'content':'{"fields":{"budget":2500000},"unsupported":[]}'}},request=httpx.Request('POST','http://127.0.0.1:11434/api/chat'))
            r=self.ask('25 lakh'); self.assertEqual(r['engine'],'ollama:test-local'); self.assertEqual(r['fields']['budget'],2500000); self.assertFalse(post.call_args.kwargs['json']['stream'])
    def test_timeout_fallback(self):
        with patch.dict(os.environ,{'BOB_LLM_PROVIDER':'ollama'}), patch('app.services.assistant.httpx.post',side_effect=httpx.ConnectError('private detail')):
            r=self.ask('3 bedrooms'); self.assertEqual(r['engine'],'regex-nlp-v1'); self.assertEqual(r['fields']['bedrooms'],3); self.assertNotIn('private detail',json.dumps(r)); self.assertTrue(r['fallback_reason'])
    def test_bad_json_fallback(self):
        with patch.dict(os.environ,{'BOB_LLM_PROVIDER':'ollama'}), patch('app.services.assistant.httpx.post') as post:
            post.return_value=httpx.Response(200,json={'message':{'content':'not json'}},request=httpx.Request('POST','http://127.0.0.1:11434/api/chat'))
            self.assertTrue(self.ask('2 bedrooms')['fallback_reason'])
    def test_invalid_model_fields(self):
        with patch.dict(os.environ,{'BOB_LLM_PROVIDER':'ollama'}), patch('app.services.assistant.httpx.post') as post:
            post.return_value=httpx.Response(200,json={'message':{'content':'{"fields":{"bedrooms":99,"parking":"yes","width":true}}'}},request=httpx.Request('POST','http://127.0.0.1:11434/api/chat'))
            r=self.ask('change requirements',{'parking':True,'width':30}); self.assertIn('bedrooms',r['issues']); self.assertIn('parking',r['missing']); self.assertIn('width',r['missing']); self.assertFalse(r['ready'])
    def test_status_static(self):
        self.assertFalse(self.client.get('/api/assistant/status').json()['configured']); self.assertEqual(self.client.get('/assistant.js').status_code,200); self.assertIn('chat-apply',self.client.get('/').text)
