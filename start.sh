#!/bin/bash

# DeepSeek Skills Console 启动脚本

echo "=========================================="
echo "  DeepSeek Skills Console"
echo "  启动中..."
echo "=========================================="
echo ""

# 检查虚拟环境
if [ ! -d ".venv" ]; then
    echo "❌ 虚拟环境不存在，请先运行："
    echo "   python3 -m venv .venv"
    echo "   source .venv/bin/activate"
    echo "   pip install -r requirements.txt"
    exit 1
fi

# 激活虚拟环境
echo "✓ 激活虚拟环境..."
source .venv/bin/activate

# 检查 API Key
if ! grep -q "DEEPSEEK_API_KEY=sk-" .env 2>/dev/null; then
    echo "❌ DEEPSEEK_API_KEY 未配置！"
    echo "   请在 .env 文件中设置你的 DeepSeek API Key"
    exit 1
fi

echo "✓ API Key 已配置"
echo ""

# 运行程序
echo "🚀 启动程序..."
echo ""
echo "提示："
echo "  • 输入问题与 DeepSeek 对话"
echo "  • DeepSeek 会自主决定是否使用技能"
echo "  • 输入 'exit' 或 'q' 退出"
echo ""
echo "=========================================="
echo ""

# 运行交互程序
python interactive.py
