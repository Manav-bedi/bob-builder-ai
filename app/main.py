from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from app.models import Requirements, Prompt
from app.services.parser import parse
from app.services.planner import plan

app=FastAPI(title='BOB The Builder AI',version='0.1.1')
@app.get('/api/health')
def health(): return {'status':'ok','version':'0.1.1'}
@app.post('/api/parse')
def parse_requirements(prompt:Prompt): return parse(prompt.text)
@app.post('/api/generate')
def generate(req:Requirements):
    try: return plan(req)
    except ValueError as exc: raise HTTPException(422,str(exc)) from exc
app.mount('/',StaticFiles(directory=Path(__file__).parent/'static',html=True),name='dashboard')
