# v0.2.0 — Hybrid requirements assistant

The original `/api/parse` remains an offline regex endpoint. The new `/api/assistant` accepts a user message and a previous explicit draft; it extracts updates using the configured model or falls back to regex. It validates each field against `Requirements`, retains valid earlier values, and asks the next deterministic question. The browser applies a complete, valid draft to the existing editable form only when the user clicks Apply. `/api/generate` independently validates requests and produces the same rule-checked geometric designs as v0.1.1.

## Start (PowerShell, project root, activated virtual environment)

Default offline mode:

```powershell
$env:BOB_LLM_PROVIDER = 'offline'
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Local model option: install Ollama from https://ollama.com/download/windows, then in PowerShell:

```powershell
ollama pull qwen2.5:3b
ollama run qwen2.5:3b
```

Exit the model chat with `/bye`. Make sure Ollama is running; if not, launch it or run `ollama serve` in a separate terminal. Then from the project terminal:

```powershell
$env:BOB_LLM_PROVIDER = 'ollama'
$env:BOB_LLM_MODEL = 'qwen2.5:3b'
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

OpenAI alternative (requires API account/key and available credits; ChatGPT subscription is separate). Use a temporary process environment variable rather than committing a secret. PowerShell:

```powershell
$env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'OpenAI API key' -AsSecureString)).Password
$env:BOB_LLM_PROVIDER = 'openai'
$env:BOB_LLM_MODEL = 'gpt-4.1-mini'
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Stop the old server before switching providers. Never put keys in source files, screenshots or Git. `.env` is ignored but not automatically loaded; this release reads process environment variables. Cloud requests send the latest message and current draft to OpenAI. Keep the development server bound to localhost; there is no authentication or production rate limiting.

## Demo

1. Open http://127.0.0.1:8000 and refresh. Use the new assistant panel.
2. Send: `40 x 60 ft in Dehradun, 3 bedrooms, 2 bathrooms, 45 lakh`.
3. When asked about parking, send `yes`.
4. When asked about floors, send `one`.
5. Review the complete draft; Apply reviewed requirements; Generate floor plans.
6. Send `remove parking` and apply again to see the revised result.
7. Send `2 floors` to demonstrate rejection; send `single floor` to correct.
8. For a model-specific demonstration, try paraphrases or explicitly metric units and verify the actual engine label. Never present regex fallback as model inference.

Status endpoint reports configuration only. The assistant response `engine` is the actual extraction path for the turn. `fallback_reason` identifies model failures; `missing`, `issues` and `question` are deterministic. `previous` is client-owned state, reset by refreshing or clicking Reset. No database or chat persistence. Unsupported features are flagged on a best-effort basis. Model extraction can still be wrong; always review the form before generating.

## Testing and limits

```powershell
python -m unittest discover -s tests -v
```

Model HTTP responses are mocked in tests; live model availability, quality and latency require local verification. This is pretrained-model inference, not training a new model. Layout generation remains deterministic heuristic search, single-floor and rectangular; building rules and rates remain illustrative. The model does not certify building compliance or generate construction-ready drawings.

API references: https://docs.ollama.com/api/chat and https://platform.openai.com/docs/api-reference/chat/create.
