#!/bin/bash

echo "启动旅游数据可视化分析系统..."

cd /workspace/projects

echo "1. 启动 FastAPI 后端服务..."
cd api
python3 main.py &
API_PID=$!
echo "后端服务 PID: $API_PID"

cd ..

echo "2. 等待后端服务启动..."
sleep 3

echo "3. 启动前端开发服务器..."
cd frontend/frontend
npm run dev &
FRONTEND_PID=$!
echo "前端服务 PID: $FRONTEND_PID"

echo ""
echo "============================================"
echo "系统启动成功！"
echo "============================================"
echo "后端 API: http://localhost:8000"
echo "前端界面: http://localhost:5173"
echo "API 文档: http://localhost:8000/docs"
echo "============================================"
echo ""
echo "按 Ctrl+C 停止所有服务"

wait $API_PID $FRONTEND_PID
