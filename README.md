# BOB — The Builder AI

Residential planning decision-support prototype | Phase I | v0.2.1

Team CSE27-462 · Graphic Era Hill University

BOB converts residential requirements into conceptual layouts, ranks candidate room arrangements, checks a configurable demonstration rule set, corrects the building envelope, and produces an interactive 2D/3D view and preliminary cost estimate.

**Research prototype only.** The rule values are invented for demonstration, not the National Building Code or Rishikesh municipal bye-laws. All dimensions, parking geometry, cost and visualizations are conceptual, not construction or approval drawings. This release uses rule-based NLP and combinatorial search, not a trained neural model or an LLM.

## Run on Windows (PowerShell)

Use Python 3.11 or later (tested with Python 3.13). From the repository root:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000 for the dashboard, or http://127.0.0.1:8000/docs for Swagger. Stop the server with Ctrl+C. If port 8000 is occupied, use `--port 8080` and update the browser URL. After the initial dependency install, the demo works offline; no Node, external assets, API key or database is required.

Linux/macOS: substitute `python3 -m venv .venv` and `.venv/bin/python` for the corresponding Windows commands.

## Quick demonstration

Paste `30 x 50 ft plot in Rishikesh, 2 bedrooms, 1 bathroom, parking, budget 30 lakh` and click **Extract requirements**. Check the fields, keep Family mode and click **Generate floor plans**. Try the three alternatives, Draft footprint, 3D furnished model, drag/zoom controls, full-height wall toggle and SVG export. Then switch to Budget mode and regenerate. Export the result as JSON.

The sample produces 1,200 searched arrangements, three ranked alternatives, an envelope of 744 ft², and an illustrative estimate of ₹13,39,200 at ₹1,800/ft². The draft violates all six demonstration checks; the corrected envelope passes those six checks. Budget mode selects a smaller feasible envelope (671.46 ft²; ₹12,08,628). An infeasible request is reported rather than forcing overlapping rooms.

## Architecture

```
Browser (HTML/CSS/JS, SVG + Canvas)
           | JSON over HTTP
           v
FastAPI request validation -> rule-based NLP extraction
           |
           v
Draft envelope -> demo rule check -> corrected envelope -> recheck
           |
           v
Candidate room allocation -> geometry filtering -> heuristic ranking
           |
           v
Shared layout JSON -> 2D view / projected 3D massing / cost / export
```

| Path | Responsibility |
| --- | --- |
| `app/main.py` | API routes and static dashboard |
| `app/models.py` | Pydantic input schemas |
| `app/services/parser.py` | Regex and number normalization for English requirements |
| `app/services/assistant.py` | Optional model adapters, conversation draft validation and offline clarification |
| `app/services/rules.py` | Envelope construction and configurable rule checks |
| `app/services/planner.py` | Unique permutations, five wing-width ratios, weighted room allocation, scoring, estimate |
| `app/services/geometry.py` | Shared wall, opening and furniture geometry |
| `app/data/demo_rules.json` | Illustrative constraint values |
| `app/static/` | Browser dashboard, SVG plan and rotatable Canvas projection |
| `tests/` | Regression tests |
| `examples/` | Reproducible sample input/output |
| `docs/DEMO.md` | Evaluation walkthrough and technical explanations |

### API

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/api/health` | Service status and version |
| POST | `/api/parse` | `{ "text": "30 x 50 ft, two bedrooms" }` -> extracted fields and review notes |
| GET | `/api/assistant/status` | Model configuration (not a connectivity test) |
| POST | `/api/assistant` | Multi-turn requirement collection, validation and clarification |
| POST | `/api/generate` | Validated planning requirements -> draft, corrected geometry, checks, alternatives, scores and estimates |
| GET | `/docs` | Interactive OpenAPI docs |

PowerShell (server running in another terminal):

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/generate -ContentType 'application/json' -InFile examples/sample-request.json | ConvertTo-Json -Depth 20
```

### Algorithm and assumptions

A single-floor rectangular footprint is split into two wings and a central corridor. The baseline enumerates unique room-type sequences and split positions, tests five wing-width ratios, allocates minimum illustrative dimensions and distributes leftover depth by room-type weights. Invalid allocations are discarded. The score penalizes distance of living room from the entry, living/kitchen separation, and bedroom/bathroom separation along the corridor, and elongated room proportions. The best distinct (non-mirrored) arrangements are returned. The search is deterministic, not ML; it is factorial in room count before duplicate elimination, deliberately bounded to small inputs. Family mode uses the full corrected envelope; Budget mode tries smaller feasible envelopes in increasing size. The budget is compared against the estimate, not enforced as a hard feasibility constraint.

### Roadmap / limitations

- v0.1.0: single-floor rectangles, limited English extraction, demonstration rules, low-wall 3D projection, area-rate estimate; no database. Location is descriptive only. Room footprints exclude explicit wall thickness and detailed architectural openings. Parking is a conceptual reserved zone, not a vehicle-access design. A failed search means this layout family could not fit, not proof of universal infeasibility.
- v0.1.1: asymmetric wing search, score explanations, shared door/window/furniture geometry, furnished cutaway projection with orbit and zoom, comparison cards, SVG export. Still single-floor, no validated wall thickness or furniture clearances.
- v0.2.0: optional OpenAI or Ollama requirement extraction, multi-turn draft, deterministic validation, clarification questions, and offline fallback. Existing spatial search is unchanged.
- v0.3.0: sourced jurisdiction rules, verified rule metadata and more geometry checks.
- v0.4.0: React/Three.js interface, material take-off, database and environmental integrations.
- Phase II: additional floors, advanced models and comparative evaluation.

See `docs/DEMO.md` for evaluation details. Use the code as a starting point, review and understand it with your team, and acknowledge AI assistance according to university policy.

## v0.2.0 model setup

See [LLM integration](docs/LLM_INTEGRATION.md) for offline, local Ollama and OpenAI setup, tests and demo prompts. No new Python dependencies. Live provider access is not required for the offline demo.


### v0.2.1 reliability hotfix
Explicit monetary extraction takes precedence over model guesses; short clarification replies are restricted to the pending field. Unsupported labels are filtered, budgets are formatted in INR, and repeated application of the same draft is prevented. Live model verification is still required.
