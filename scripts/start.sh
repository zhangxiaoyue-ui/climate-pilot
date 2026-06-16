#!/usr/bin/env bash
set -e

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

echo "========================================="
echo "  ClimatePilot — 一键启动"
echo "========================================="

# Check .env
if [ ! -f .env ]; then
    echo "[!] .env 文件未找到，从 .env.example 复制..."
    cp .env.example .env
    echo "[!] 请编辑 .env 填入 API Keys 后重新运行"
    echo "    OPENAI_API_KEY=sk-..."
    echo "    OPENWEATHER_API_KEY=..."
    exit 1
fi

# Export env vars
set -a
source .env
set +a

# Backend setup
echo ""
echo "[1/4] 安装后端依赖..."
cd "$ROOT_DIR/backend"
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null || true
pip install -q -r requirements.txt

echo "[2/4] 启动后端 (port 8000)..."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Frontend setup
echo "[3/4] 安装前端依赖..."
cd "$ROOT_DIR/frontend"
if [ ! -d "node_modules" ]; then
    npm install --silent
fi

echo "[4/4] 启动前端 (port 3000)..."
npm run dev &
FRONTEND_PID=$!

echo ""
echo "========================================="
echo "  ClimatePilot 启动完成!"
echo "  前端: http://localhost:3000"
echo "  后端: http://localhost:8000"
echo "  API文档: http://localhost:8000/docs"
echo "========================================="
echo ""
echo "按 Ctrl+C 停止所有服务"

# Cleanup on exit
cleanup() {
    echo ""
    echo "正在停止服务..."
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    echo "已停止。"
}
trap cleanup EXIT

wait
