#!/bin/bash
# WispByte一键部署脚本

echo "🚀 部署到WispByte..."

# 1. 添加swap
sudo fallocate -l 1G /swapfile 2>/dev/null && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile

# 2. 安装依赖
sudo apt update && sudo apt install -y python3 python3-pip git --no-install-recommends

# 3. 部署项目
mkdir -p ~/zlibrary-bot && cd ~/zlibrary-bot
rsync -av /home/yiyu/project/workspace/zlibrary-to-notebooklm/ . --exclude='.git' --exclude='__pycache__' 2>/dev/null || cp -r /home/yiyu/project/workspace/zlibrary-to-notebooklm/* .

# 4. 安装Python依赖
python3 -m venv venv
source venv/bin/activate
pip install python-telegram-bot python-dotenv playwright beautifulsoup4 lxml
playwright install chromium

# 5. 配置环境
cp .env.example .env
echo "请编辑 .env 文件填入 TELEGRAM_BOT_TOKEN"

# 6. 启动脚本
cat > start.sh << 'EOF'
#!/bin/bash
cd ~/zlibrary-bot
source venv/bin/activate
echo 3 | sudo tee /proc/sys/vm/drop_caches > /dev/null
python3 scripts/tg_bot_lite.py
EOF
chmod +x start.sh

echo "✅ 部署完成！运行: ./start.sh"