from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from app.models import Requirements, Prompt, AssistantRequest
from app.services.parser import parse
from app.services.planner import plan
from app.services.assistant import converse, config

app=FastAPI(title='BOB The Builder AI',version='0.2.1')
@app.get('/api/health')
def health(): return {'status':'ok','version':'0.2.1'}
@app.post('/api/parse')
def parse_requirements(prompt:Prompt): return parse(prompt.text)
@app.get('/api/assistant/status')
def assistant_status(): return config()
@app.post('/api/assistant')
def assistant(req:AssistantRequest): return converse(req.text, req.previous)
@app.post('/api/generate')
def generate(req:Requirements):
    try: return plan(req)
    except ValueError as exc: raise HTTPException(422,str(exc)) from exc
app.mount('/',StaticFiles(directory=Path(__file__).parent/'static',html=True),name='dashboard')
