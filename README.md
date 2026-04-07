# Offline Customer Support Chatbot with Ollama + Llama 3.2

## Project Objective
This project builds a fully offline customer support chatbot for a fictional e-commerce brand (Chic Boutique) using:
- Ollama as the local model server
- Meta Llama 3.2 3B (`llama3.2:3b`) as the inference model

The experiment compares **Zero-Shot** and **One-Shot** prompt engineering for customer support quality.

## Why this matters
Running locally provides:
- Strong data privacy (no customer data sent to third-party APIs)
- Lower ongoing cost (no token billing)
- Operational independence from external model providers

## Repository Structure

```text
.
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── chatbot.py
├── README.md
├── setup.md
├── report.md
├── prompts/
│   ├── zero_shot_template.txt
│   └── one_shot_template.txt
└── eval/
    └── results.md
```

## Methodology Summary
1. Prepare 20 e-commerce queries adapted from Ubuntu Dialogue support-style intents.
2. Build two prompt templates:
   - Zero-shot: instructions + query placeholder
   - One-shot: instructions + exactly one example + query placeholder
3. For each query:
   - Generate one zero-shot response
   - Generate one one-shot response
4. Log outputs in `eval/results.md`.
5. Score each response by:
   - Relevance (1-5)
   - Coherence (1-5)
   - Helpfulness (1-5)

## Run Instructions
See `setup.md` for full setup.

Quick run:

```powershell
python chatbot.py
```

Optional score prefill:

```powershell
python chatbot.py --auto-score
```

## Docker Run

Build and run using Docker (container connects to host Ollama on Windows/macOS):

```powershell
docker build -t offline-chatbot .
docker run --rm -e OLLAMA_ENDPOINT=http://host.docker.internal:11434/api/generate -v ${PWD}/eval:/app/eval offline-chatbot
```

Or with compose:

```powershell
docker compose up --build
```

## API Integration Details
- Endpoint: `http://localhost:11434/api/generate`
- Method: `POST`
- Payload keys:
  - `model`: `llama3.2:3b`
  - `prompt`: formatted template string
  - `stream`: `false`

## Deliverables
- Functional Python client: `chatbot.py`
- Prompt templates: `prompts/zero_shot_template.txt`, `prompts/one_shot_template.txt`
- Evaluation log: `eval/results.md`
- Analysis report: `report.md`
- Setup instructions: `setup.md`

## Notes
- This project is fully local/offline after model download.
- Manual scoring is recommended for final submission quality.
- Defaults are evaluator-compliant: endpoint `http://localhost:11434/api/generate` and model `llama3.2:3b`.
