#!/bin/bash
# 服务器部署脚本

set -e

echo "🚀 开始部署 Z-Library Telegram Bot..."

# 1. 更新系统
echo "📦 更新系统包..."
sudo apt update && sudo apt upgrade -y

# 2. 安装依赖
echo "📦 安装系统依赖..."
sudo apt install -y python3 python3-pip python3-venv git

# 3. 创建应用目录
echo "📁 创建应用目录..."
APP_DIR="/opt/zlibrary-bot"
sudo mkdir -p $APP_DIR
sudo chown $USER:$USER $APP_DIR

# 4. 克隆或复制项目
echo "📥 部署项目文件..."
cd $APP_DIR
# 如果是本地复制
if [ -d "$HOME/project/workspace/zlibrary-to-notebooklm" ]; then
    cp -r $HOME/project/workspace/zlibrary-to-notebooklm/* .
else
    git clone https://github.com/zstmfhy/zlibrary-to-notebooklm.git .
fi

# 5. 创建虚拟环境
echo "🐍 创建Python虚拟环境..."
python3 -m venv venv
source venv/bin/activate

# 6. 安装依赖
echo "📦 安装Python依赖..."
pip install --upgrade pip
pip install -r requirements.txt

# 7. 安装Playwright浏览器
echo "🌐 安装Playwright浏览器..."
playwright install chromium

# 8. 创建数据目录
echo "📁 创建数据目录..."
mkdir -p data
mkdir -p logs

# 9. 配置环境变量
echo "⚙️  配置环境变量..."
if [ ! -f .env ]; then
    cat > .env << 'ENVEOF'
# Telegram Bot Token (从 @BotFather 获取)
TELEGRAM_BOT_TOKEN=your_bot_token_here

# 允许访问的用户ID (可选,留空允许所有用户)
ALLOWED_USER_IDS=
ENVEOF
    echo "📝 请编辑 .env 文件填入你的 Bot Token"
fi

echo "✅ 部署完成！"
echo ""
echo "📋 后续步骤："
echo "1. 编辑 /opt/zlibrary-bot/.env 填入 Bot Token"
echo "2. 运行: python3 scripts/login.py (登录Z-Library)"
echo "3. 运行: python3 scripts/run_bot.py (启动Bot)"
echo ""
echo "🎉 部署脚本执行完毕！"
