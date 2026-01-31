# 🚀 服务器部署指南

## 推荐服务器配置

| 配置项 | 最低要求 | 推荐配置 |
|--------|---------|---------|
| CPU | 1核 | 2核+ |
| 内存 | 1GB | 2GB+ |
| 存储 | 10GB | 20GB+ |
| 网络 | 能访问Z-Library | 能访问Z-Library |

**推荐服务商：**
- DigitalOcean ($6/月)
- Vultr ($5/月)
- AWS Lightsail ($5/月)
- 阿里云/腾讯云 (国内服务器可能无法访问Z-Library)

---

## 部署方式一：VPS/云服务器 (推荐)

### 步骤1: 准备服务器

```bash
# 连接到服务器 (替换为你的服务器IP)
ssh root@your-server-ip

# 更新系统
apt update && apt upgrade -y
```

### 步骤2: 一键部署

```bash
# 下载部署脚本
curl -fsSL https://raw.githubusercontent.com/your-repo/main/deploy/install.sh | bash

# 或手动执行
cd /opt
git clone https://github.com/zstmfhy/zlibrary-to-notebooklm.git zlibrary-bot
cd zlibrary-bot
chmod +x deploy/install.sh
./deploy/install.sh
```

### 步骤3: 配置Bot

```bash
cd /opt/zlibrary-bot

# 编辑配置文件
nano .env

# 填入你的Bot Token
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrSTUvwxyz
ALLOWED_USER_IDS=your_telegram_id

# 登录Z-Library
python3 scripts/login.py
# 按提示在浏览器中完成登录
```

### 步骤4: 配置systemd服务 (后台运行)

```bash
# 复制服务文件
sudo cp deploy/zlibrary-bot.service /etc/systemd/system/

# 创建专用用户
sudo useradd -r -s /bin/false zlibrary
sudo chown -R zlibrary:zlibrary /opt/zlibrary-bot

# 启用服务
sudo systemctl daemon-reload
sudo systemctl enable zlibrary-bot
sudo systemctl start zlibrary-bot

# 查看状态
sudo systemctl status zlibrary-bot

# 查看日志
sudo tail -f /opt/zlibrary-bot/logs/bot.log
```

### 常用命令

```bash
# 启动Bot
sudo systemctl start zlibrary-bot

# 停止Bot
sudo systemctl stop zlibrary-bot

# 重启Bot
sudo systemctl restart zlibrary-bot

# 查看日志
sudo journalctl -u zlibrary-bot -f

# 查看错误日志
sudo tail -f /opt/zlibrary-bot/logs/bot-error.log
```

---

## 部署方式二：Docker部署

### 步骤1: 安装Docker

```bash
# 安装Docker
curl -fsSL https://get.docker.com | sh

# 安装docker-compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 步骤2: 部署Bot

```bash
# 创建项目目录
mkdir -p /opt/zlibrary-bot && cd /opt/zlibrary-bot

# 复制部署文件
cp /home/yiyu/project/workspace/zlibrary-to-notebooklm/deploy/* .

# 编辑环境变量
nano .env
# 填入:
# TELEGRAM_BOT_TOKEN=your_token
# ALLOWED_USER_IDS=your_id

# 启动容器
docker-compose up -d

# 登录Z-Library (进入容器)
docker-compose exec zlibrary-bot python3 scripts/login.py

# 查看日志
docker-compose logs -f
```

### Docker常用命令

```bash
# 启动
docker-compose up -d

# 停止
docker-compose down

# 重启
docker-compose restart

# 查看日志
docker-compose logs -f

# 进入容器
docker-compose exec zlibrary-bot bash

# 更新镜像
docker-compose pull
docker-compose up -d
```

---

## 部署方式三：免费平台 (Railway/Render)

### Railway部署

1. **注册账号**
   - 访问 https://railway.app/
   - 用GitHub账号登录

2. **部署项目**
   - 点击 "New Project"
   - 选择 "Deploy from GitHub repo"
   - 选择你的仓库
   - 添加环境变量 `TELEGRAM_BOT_TOKEN`

3. **注意事项**
   - 免费额度：$5/月 或 500小时/月
   - 需要添加信用卡才能持续运行

### Render部署

1. **注册账号**
   - 访问 https://render.com/
   - 用GitHub账号登录

2. **创建Web Service**
   - 选择你的GitHub仓库
   - 环境选择 `Python 3`
   - Build Command: `pip install -r requirements.txt && playwright install chromium`
   - Start Command: `python scripts/run_bot.py`

3. **添加环境变量**
   - 在 Dashboard 中添加 `TELEGRAM_BOT_TOKEN`

---

## 🔒 安全建议

### 1. 防火墙配置

```bash
# 仅开放必要端口
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow ssh
sudo ufw enable
```

### 2. 使用非root用户运行

```bash
# 创建专用用户
sudo useradd -r -m -s /bin/bash zlibrary
sudo usermod -aG sudo zlibrary

# 设置权限
sudo chown -R zlibrary:zlibrary /opt/zlibrary-bot
sudo chmod 600 /opt/zlibrary-bot/.env
```

### 3. 定期备份

```bash
# 创建备份脚本
cat > /opt/zlibrary-bot/backup.sh << 'BACKUP'
#!/bin/bash
BACKUP_DIR="/opt/backups/zlibrary-bot"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR

# 备份配置文件
tar czf $BACKUP_DIR/config_$DATE.tar.gz -C /opt/zlibrary-bot .env

# 备份Z-Library会话
tar czf $BACKUP_DIR/session_$DATE.tar.gz -C /root .zlibrary

# 保留最近7天的备份
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
BACKUP
chmod +x /opt/zlibrary-bot/backup.sh

# 添加定时任务
crontab -e
# 添加: 0 2 * * * /opt/zlibrary-bot/backup.sh
```

---

## 📊 监控与维护

### 设置监控 (可选)

```bash
# 安装监控工具
sudo apt install htop iotop

# 查看资源使用
htop

# 查看磁盘空间
df -h

# 查看内存
free -h
```

### 日志轮转

```bash
# 安装logrotate
sudo apt install logrotate

# 配置日志轮转
sudo tee /etc/logrotate.d/zlibrary-bot << 'LOGROTATE'
/opt/zlibrary-bot/logs/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 644 zlibrary zlibrary
}
LOGROTATE
```

---

## 🚨 故障排查

### Bot频繁重启

```bash
# 查看错误日志
sudo tail -f /opt/zlibrary-bot/logs/bot-error.log

# 检查资源使用
sudo systemctl status zlibrary-bot
free -h

# 可能原因：
# 1. 内存不足 (需要2GB+)
# 2. Token错误
# 3. Z-Library会话过期
```

### 无法访问Z-Library

```bash
# 测试连接
curl -I https://zh.zlib.li

# 如果无法访问,可能需要：
# 1. 更换服务器地区
# 2. 使用代理/VPN
# 3. 尝试备用域名
```

### 服务无法启动

```bash
# 检查配置文件
python3 -c "from scripts.config import config; print(config.validate())"

# 检查权限
ls -la /opt/zlibrary-bot/
sudo systemctl status zlibrary-bot

# 手动测试启动
cd /opt/zlibrary-bot
source venv/bin/activate
python3 scripts/run_bot.py
```

---

## 💰 成本估算

| 方案 | 月费用 | 说明 |
|------|--------|------|
| VPS (1核1G) | $5-6 | 适合个人使用 |
| VPS (2核2G) | $10-12 | 推荐配置 |
| Railway | $0-5 | 免费额度有限 |
| Render | $0 | 免费但可能休眠 |
| 自己的服务器 | $0 | 需要已有设备 |

---

## 📞 技术支持

遇到问题？
1. 查看日志：`sudo tail -f /opt/zlibrary-bot/logs/bot.log`
2. 检查服务状态：`sudo systemctl status zlibrary-bot`
3. 提交GitHub Issue

---

**部署完成！你的Bot现在可以24/7运行了** 🎉
