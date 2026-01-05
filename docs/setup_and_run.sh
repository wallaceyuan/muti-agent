#!/bin/bash

# 智能诊疗助手 - 快速启动脚本
# 用于配置环境和启动系统

set -e  # 遇到错误立即退出

echo "========================================"
echo "🏥 智能诊疗助手 - 环境配置和启动"
echo "========================================"
echo ""

# 检查 Python 版本
echo "1️⃣  检查 Python 版本..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "   ✓ Python 版本: $PYTHON_VERSION"

# 检查是否存在虚拟环境
if [ ! -d "venv" ]; then
    echo ""
    echo "2️⃣  创建虚拟环境..."
    python3 -m venv venv
    echo "   ✓ 虚拟环境创建成功"
else
    echo ""
    echo "2️⃣  虚拟环境已存在"
fi

# 激活虚拟环境
echo ""
echo "3️⃣  激活虚拟环境..."
source venv/bin/activate
echo "   ✓ 虚拟环境已激活"

# 安装依赖
echo ""
echo "4️⃣  安装依赖包..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r requirements-medical-tools.txt
echo "   ✓ 依赖包安装完成"

# 检查 .env 文件
echo ""
echo "5️⃣  检查环境变量配置..."

if [ ! -f ".env" ]; then
    echo "   ⚠️  未找到 .env 文件"
    echo "   📝 正在创建 .env 文件..."

    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "   ✓ 已创建 .env 文件（基于 .env.example）"
    else
        cat > .env << EOF
# OpenAI API Key (必需)
OPENAI_API_KEY=

# Tavily API Key (推荐)
TAVILY_API_KEY=
EOF
        echo "   ✓ 已创建 .env 文件"
    fi

    echo ""
    echo "   ⚠️  请编辑 .env 文件，填入您的 API Keys："
    echo "   - OPENAI_API_KEY (必需)"
    echo "   - TAVILY_API_KEY (推荐)"
    echo ""
    read -p "   是否现在编辑？(y/n) [n]: " edit_now

    if [ "$edit_now" = "y" ] || [ "$edit_now" = "Y" ]; then
        ${EDITOR:-nano} .env
    else
        echo "   💡 稍后请手动编辑: nano .env 或 vim .env"
    fi
else
    echo "   ✓ 找到 .env 文件"
fi

# 加载环境变量
echo ""
echo "6️⃣  加载环境变量..."
export $(cat .env | grep -v '^#' | xargs)

# 检查必需的 API Keys
echo ""
echo "7️⃣  检查 API Keys..."

if [ -z "$OPENAI_API_KEY" ]; then
    echo "   ❌ OPENAI_API_KEY 未设置"
    echo "   💡 请在 .env 文件中设置 OPENAI_API_KEY"
    exit 1
else
    echo "   ✓ OPENAI_API_KEY 已设置"
fi

if [ -z "$TAVILY_API_KEY" ]; then
    echo "   ⚠️  TAVILY_API_KEY 未设置（可选）"
    echo "   💡 获取免费 API Key: https://tavily.com/"
else
    echo "   ✓ TAVILY_API_KEY 已设置"
fi

# 启动系统
echo ""
echo "========================================"
echo "✅ 环境配置完成！"
echo "========================================"
echo ""
echo "请选择运行模式："
echo "  1. 交互式问诊（增强版 - 集成外部工具）"
echo "  2. 演示模式（增强版 - 集成外部工具）"
echo "  3. 原版（无外部工具）"
echo ""
read -p "请输入选项 (1/2/3) [1]: " choice

case $choice in
    2)
        echo ""
        echo "🚀 启动演示模式..."
        python run_medical_system_with_tools.py
        ;;
    3)
        echo ""
        echo "🚀 启动原版..."
        python run_medical_system.py
        ;;
    *)
        echo ""
        echo "🚀 启动交互式模式..."
        python run_medical_system_with_tools.py
        ;;
esac
