# Tamil Nadu Volunteers (TNV) AI Chatbot

An open, low-latency, and privacy-preserving AI chatbot designed for Tamil Nadu Volunteers.

The system connects a modern React chat interface to a secured Flask backend API, powered by a local 4-bit quantized DeepSeek-R1 inference server via `llama.cpp`.

```
┌────────────────────────────────┐       HTTP / JSON       ┌───────────────────────────────┐
│     React Chatbot Frontend     │ ──────────────────────> │       Flask Backend API       │
│      (Vite — Port 5173)        │ <────────────────────── │         (Port 5000)           │
└────────────────────────────────┘      Reverse Proxy      └──────────────┬────────────────┘
                                                                          │
                                                           Bearer Token   │ OpenAI-Compatible
                                                           Authentication │ Loopback Request
                                                                          ▼
                                                           ┌───────────────────────────────┐
                                                           │       llama.cpp Server        │
                                                           │   DeepSeek-R1-Distill-1.5B    │
                                                           │         (Port 8080)           │
                                                           └───────────────────────────────┘
```

---

## Key Features

- **Local Inference with DeepSeek-R1**: Runs `DeepSeek-R1-Distill-Qwen-1.5B` locally using quantized GGUF weights without requiring external cloud API keys or GPU hardware.
- **Secure Flask API Gateway**: Enforces Bearer token authentication, request schema sanitization, payload limits, and origin controls (CORS).
- **Responsive React UI**: Modern interface with real-time response rendering, conversation history, and local developer key configuration.
- **Independent API Interface**: Directly integrate third-party applications and automated scripts via standard JSON REST endpoints.
- **Automated Test Suite**: Comprehensive unit tests with mocked endpoints (`pytest`) and live integration tests against the actual model runtime (`live_smoke_test.py`).

---

## Project Structure

```text
tnv-ai-chatbot/
│
├── backend/
│   ├── app.py                 # Flask API gateway & authentication server
│   ├── generate_key.py        # Cryptographic API key generator
│   ├── live_smoke_test.py     # Live integration test against real model
│   ├── requirements.txt       # Python dependencies
│   ├── .env.example           # Environment template
│   └── tests/
│       └── test_app.py        # Automated unit tests
│
├── frontend/
│   ├── src/
│   │   ├── main.jsx           # React chat application
│   │   └── style.css          # Design system & styles
│   ├── index.html             # HTML entry point
│   ├── package.json           # Frontend dependencies
│   └── vite.config.js         # Vite configuration & proxy settings
│
├── .gitignore
├── API_USAGE.md               # API integration guide
├── README.md                  # Project documentation
└── SUBMISSION_CHECKLIST.md    # Verification & acceptance criteria
```

---

## Quick Start (Windows Setup)

### 1. Prerequisites
- Python 3.10 or newer
- Node.js (v18+) and npm
- Windows Package Manager (`winget`) or Git

### 2. Download Model Weights
Download the quantized 4-bit GGUF model:
- **Model**: `DeepSeek-R1-Distill-Qwen-1.5B` (Q4_0 GGUF, ~1.07 GB)
- **Hugging Face Link**: [ggml-org/DeepSeek-R1-Distill-Qwen-1.5B-Q4_0-GGUF](https://huggingface.co/ggml-org/DeepSeek-R1-Distill-Qwen-1.5B-Q4_0-GGUF)
- Save to `C:\models\deepseek-r1-distill-qwen-1.5b-q4_0.gguf`.

```powershell
New-Item -ItemType Directory -Path "C:\models" -Force
curl.exe -L -o "C:\models\deepseek-r1-distill-qwen-1.5b-q4_0.gguf" "https://huggingface.co/ggml-org/DeepSeek-R1-Distill-Qwen-1.5B-Q4_0-GGUF/resolve/main/deepseek-r1-distill-qwen-1.5b-q4_0.gguf"
```

### 3. Start Inference Engine (Terminal 1 — Port 8080)
Start the `llama-server` runtime:

```powershell
llama-server.exe -m "C:\models\deepseek-r1-distill-qwen-1.5b-q4_0.gguf" -c 2048 -t 4 --host 127.0.0.1 --port 8080 --alias DeepSeek-R1-Distill-Qwen-1.5B --reasoning-format none
```

> **Windows 11 Smart App Control Note:** If unsigned GitHub binaries are blocked by your machine's Application Control policy, you can use the Authenticode-signed runtime bundled with Ollama located at:
> `C:\Users\<User>\AppData\Local\Programs\Ollama\lib\ollama\llama-server.exe`

### 4. Configure & Start Flask Backend (Terminal 2 — Port 5000)

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python generate_key.py
```

Copy the generated API key (starts with `tnv_...`) into `.env`:
```ini
TNV_API_KEY=your_generated_key_here
INFERENCE_URL=http://127.0.0.1:8080/v1/chat/completions
MODEL_NAME=DeepSeek-R1-Distill-Qwen-1.5B
MAX_OUTPUT_TOKENS=1024
INFERENCE_TIMEOUT_SECONDS=180
ALLOWED_ORIGINS=http://localhost:5173
```

Then start the server:
```powershell
python app.py
```
Check health at: [http://127.0.0.1:5000/health](http://127.0.0.1:5000/health)

### 5. Start React Chatbot (Terminal 3 — Port 5173)

```powershell
cd frontend
npm install
npm run dev
```

Open **[http://127.0.0.1:5173](http://127.0.0.1:5173)** in your browser, enter your generated API key in the sidebar, and begin chatting.

---

## API Usage & Independent Integration

Any authorized external application can query the API using standard HTTP POST requests:

```powershell
$headers = @{ Authorization = "Bearer YOUR_GENERATED_KEY" }
$body = @{
    messages = @(
        @{ role = "user"; content = "What is artificial intelligence?" }
    )
    max_tokens = 128
} | ConvertTo-Json -Depth 5

Invoke-RestMethod -Uri "http://127.0.0.1:5000/v1/chat" -Method POST -Headers $headers -ContentType "application/json" -Body $body
```

**Response Format:**
```json
{
  "model": "DeepSeek-R1-Distill-Qwen-1.5B",
  "reply": "Artificial intelligence refers to...",
  "request_id": "499e4044-1473-4e04-880a-348efcf6b000"
}
```

---

## Verification & Testing

### Unit Tests
```powershell
cd backend
pytest
```

### Live Smoke Test (Verifies Actual DeepSeek Inference)
```powershell
cd backend
python live_smoke_test.py --key "YOUR_GENERATED_KEY"
```

Expected output:
```text
PASS /health
PASS rejects invalid key
PASS live DeepSeek response in 4.24s; model=DeepSeek-R1-Distill-Qwen-1.5B
```

---

## DeepSeek final-answer handling

Flask strips completed model reasoning blocks before returning an answer to React. Incomplete reasoning blocks and generation stopped by the output-token limit are reported as errors rather than displayed as unfinished text.

For existing local installations, update backend/.env to MAX_OUTPUT_TOKENS=1024 and restart Flask; pulling this branch does not overwrite local .env files. Longer output may require more inference time. Run python -m pytest from backend/ to check regression tests.

## Security Best Practices

- Keep `llama-server` bound strictly to loopback (`127.0.0.1`). Never expose port `8080` to public networks.
- Never commit `.env` or hardcode API credentials into source code.
- In production, deploy Flask using a production WSGI/ASGI server (e.g. Gunicorn/Uvicorn behind Nginx with SSL/TLS).
- For public client deployment, authenticate end users on the server rather than exposing long-lived service API keys to client browsers.

---

## License

This project is developed for the Tamil Nadu Volunteers initiative. Distributed under the MIT License.
