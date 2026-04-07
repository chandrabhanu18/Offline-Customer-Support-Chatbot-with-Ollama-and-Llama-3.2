FROM python:3.10-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY chatbot.py /app/chatbot.py
COPY prompts /app/prompts
COPY eval /app/eval

# Keep required defaults; can be overridden at runtime.
ENV OLLAMA_ENDPOINT=http://localhost:11434/api/generate
ENV MODEL_NAME=llama3.2:3b
ENV OLLAMA_TIMEOUT_SECONDS=120

CMD ["python", "chatbot.py", "--auto-score"]
