#!/bin/bash

# K8s 运维知识库问答 Agent 启动脚本

cd "$(dirname "$0")"

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 Python 3"
    exit 1
fi

# 检查 API Key
if [ -z "$DEEPSEEK_API_KEY" ]; then
    echo "⚠️  警告: 未设置 DEEPSEEK_API_KEY"
    echo "请运行: export DEEPSEEK_API_KEY='your-key-here'"
    exit 1
fi

# 安装依赖（如果需要）
if ! python3 -c "import openai" 2>/dev/null; then
    echo "📦 安装依赖..."
    pip install openai
fi

if ! python3 -c "import prometheus_client" 2>/dev/null; then
    echo "📦 安装依赖..."
    pip install prometheus-client
fi

# 运行 Agent
cd src
python3 k8s_agent.py "$@"
