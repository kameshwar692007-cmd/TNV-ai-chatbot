#!/usr/bin/env bash
set -euo pipefail

echo "=================================================="
echo " Tamil Nadu Volunteers AI - Oracle Cloud Setup   "
echo "=================================================="

# 1. Update system packages and install build tools
echo "[1/6] Installing build dependencies & Python..."
sudo apt update
sudo apt install -y git cmake build-essential curl python3-venv python3-pip

# 2. Build llama.cpp natively for ARM64 CPU (with NEON acceleration)
echo "[2/6] Building llama.cpp for ARM64..."
if [ ! -f "$HOME/llama.cpp/build/bin/llama-server" ]; then
    rm -rf "$HOME/llama.cpp"
    git clone https://github.com/ggml-org/llama.cpp.git "$HOME/llama.cpp"
    cd "$HOME/llama.cpp"
    cmake -B build -DCMAKE_BUILD_TYPE=Release
    cmake --build build --config Release -j "$(nproc)"
else
    echo "llama-server already compiled."
fi

# 3. Download DeepSeek-R1-Distill-Qwen-1.5B GGUF Model
echo "[3/6] Downloading DeepSeek-R1 model weights (~1.07 GB)..."
mkdir -p "$HOME/models"
MODEL_FILE="$HOME/models/deepseek-r1-distill-qwen-1.5b-q4_0.gguf"
if [ ! -f "$MODEL_FILE" ]; then
    curl -fL --retry 3 \
      -o "$MODEL_FILE" \
      "https://huggingface.co/ggml-org/DeepSeek-R1-Distill-Qwen-1.5B-Q4_0-GGUF/resolve/main/deepseek-r1-distill-qwen-1.5b-q4_0.gguf"
else
    echo "Model already downloaded."
fi

# 4. Set up Flask virtual environment and dependencies
echo "[4/6] Setting up Flask backend virtual environment..."
APP_DIR="$HOME/TNV-ai-chatbot/backend"
if [ ! -d "$APP_DIR" ]; then
    # Fallback if run from current working repo directory
    APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../backend" && pwd)"
fi

cd "$APP_DIR"
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 5. Generate secure production API key
echo "[5/6] Generating server secret..."
if [ ! -f .env ]; then
    NEW_KEY=$(python generate_key.py)
    cat <<EOF > .env
TNV_API_KEY=$NEW_KEY
INFERENCE_URL=http://127.0.0.1:8080/v1/chat/completions
MODEL_NAME=DeepSeek-R1-Distill-Qwen-1.5B
MAX_OUTPUT_TOKENS=1024
INFERENCE_TIMEOUT_SECONDS=180
ALLOWED_ORIGINS=*
EOF
    chmod 600 .env
    echo "Generated new production key in .env"
else
    echo ".env already exists, preserving existing secrets."
fi

# 6. Install Systemd Services for background persistence
echo "[6/6] Configuring systemd services..."

# Llama server service
sudo tee /etc/systemd/system/llama-server.service > /dev/null <<EOF
[Unit]
Description=Llama.cpp DeepSeek Inference Server
After=network.target

[Service]
Type=simple
User=$USER
ExecStart=$HOME/llama.cpp/build/bin/llama-server -m $MODEL_FILE -c 2048 -t $(nproc) --reasoning-format none --host 127.0.0.1 --port 8080 --alias DeepSeek-R1-Distill-Qwen-1.5B
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

# Flask backend service (Gunicorn)
sudo tee /etc/systemd/system/tnv-backend.service > /dev/null <<EOF
[Unit]
Description=TNV AI Chatbot Flask Backend
After=network.target llama-server.service

[Service]
Type=simple
User=$USER
WorkingDirectory=$APP_DIR
EnvironmentFile=$APP_DIR/.env
ExecStart=$APP_DIR/.venv/bin/gunicorn --workers 2 --threads 4 --bind 127.0.0.1:5000 app:app
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now llama-server
sudo systemctl enable --now tnv-backend

echo "=================================================="
echo " Setup complete! Services status:"
echo " - llama-server: $(systemctl is-active llama-server)"
echo " - tnv-backend:  $(systemctl is-active tnv-backend)"
echo "=================================================="
EOF