FROM python:3.11-slim

WORKDIR /app

# Install dependencies required by the script and environment
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy logic and config files
COPY . .

# Expose standard HF Space port
EXPOSE 7860
ENV PORT=7860
ENV HOST=0.0.0.0

# Start OpenEnv server utilizing the core HTTP/WS engine automatically
CMD ["uvicorn", "server.app:app", "--host", "0.0.0.0", "--port", "7860"]
