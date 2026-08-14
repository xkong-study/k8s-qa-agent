#!/bin/bash

# 初始化脚本

cd "$(dirname "$0")"

echo "🚀 K8s 运维知识库问答 Agent - 初始化"
echo "================================================"

# 检查 Python
echo "✓ 检查 Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 Python 3，请先安装"
    exit 1
fi

# 检查 pip
echo "✓ 检查 pip..."
if ! python3 -m pip --version &> /dev/null; then
    echo "❌ 未找到 pip，请先安装"
    exit 1
fi

# 安装依赖
echo "✓ 安装依赖..."
pip install anthropic

# 检查 API Key
echo ""
echo "================================================"
echo "API Key 配置"
echo "================================================"

if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo ""
    echo "请获取 API Key: https://console.anthropic.com/account/keys"
    echo ""
    read -p "输入你的 ANTHROPIC_API_KEY: " api_key
    export ANTHROPIC_API_KEY="$api_key"

    # 保存到 .env（可选）
    read -p "是否保存 API Key 到 .env 文件？(y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "ANTHROPIC_API_KEY=\"$api_key\"" > .env
        echo "✓ 已保存到 .env 文件"
        echo "注意: .gitignore 中已包含 .env，不会提交到 git"
    fi
else
    echo "✓ 已检测到 ANTHROPIC_API_KEY"
fi

# 检查文档
echo ""
echo "================================================"
echo "文档检查"
echo "================================================"

if [ ! -d "data/docs" ]; then
    echo "❌ 文档目录不存在"
    exit 1
fi

doc_count=$(find data/docs -name "*.md" | wc -l)
echo "✓ 已检测到 $doc_count 个文档文件"

# 创建索引目录
mkdir -p data/faiss_index

echo ""
echo "================================================"
echo "✅ 初始化完成！"
echo "================================================"
echo ""
echo "接下来："
echo ""
echo "1️⃣  运行示例："
echo "   python3 examples.py"
echo ""
echo "2️⃣  开始交互式问答："
echo "   ./run.sh"
echo ""
echo "3️⃣  单个查询："
echo "   ./run.sh '如何安全地清空 Kubernetes 节点？'"
echo ""
