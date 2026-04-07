# Setup Guide

## 1. Install Ollama
1. Download and install Ollama from the official website: https://ollama.com/download
2. Verify installation:
   ```powershell
   ollama --version
   ```

## 2. Pull the required model
```powershell
ollama pull llama3.2:3b
```

## 3. Create and activate Python virtual environment
From the project root:

```powershell
python -m venv venv
venv\Scripts\Activate
```

## 4. Install Python dependencies
```powershell
pip install requests datasets
```

## 5. Ensure Ollama server is running
On Windows/macOS, launching Ollama usually starts the local service.

Optional verification:
```powershell
curl http://localhost:11434/api/tags
```

## 6. Run the chatbot evaluation
```powershell
python chatbot.py
```

This generates:
- `eval/results.md` with responses for 20 queries x 2 prompting methods.

Optional (pre-fill rubric scores):
```powershell
python chatbot.py --auto-score
```

## 7. Manually review and finalize scores
Open `eval/results.md` and adjust scores for relevance, coherence, and helpfulness.

## 8. Run with Docker (Optional)
Build image:

```powershell
docker build -t offline-chatbot .
```

Run container and write output to local `eval/results.md`:

```powershell
docker run --rm -e OLLAMA_ENDPOINT=http://host.docker.internal:11434/api/generate -v ${PWD}/eval:/app/eval offline-chatbot
```

Compose alternative:

```powershell
docker compose up --build
```

## Troubleshooting
- If you get connection errors, confirm Ollama is running and reachable at `http://localhost:11434`.
- If responses are slow, that is expected on CPU-only inference.
- If `llama3.2:3b` is missing, run `ollama pull llama3.2:3b` again.
- In Docker, use `host.docker.internal` instead of `localhost` to reach Ollama running on the host machine.
