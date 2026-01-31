# WispByte 512MB + 1GB 部署优化指南

## ⚠️ 资源限制说明

**512MB内存 + 1GB存储是极限配置！**

| 资源 | 需求 | 可用 | 状态 |
|------|------|------|------|
| 内存 | 600MB+ | 512MB | ⚠️ 紧张 |
| 存储 | 2GB+ | 1GB | ❌ 不足 |

**预期表现：**
- Bot可以运行，但较慢
- 处理一本书需要5-10分钟
- 可能偶发卡顿或重启
- 需要频繁清理空间

---

## 🚀 优化部署步骤

### 步骤1: 添加Swap空间（必须！）

```bash
# 创建1GB swap文件（虚拟内存）
sudo fallocate -l 1G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# 开机自动启用swap
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# 验证
free -h
# 应该显示Swap: 1.0G
```

### 步骤2: 安装精简版系统

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装必要依赖（不安装多余包）
sudo apt install -y python3 python3-pip git --no-install-recommends

# 清理
sudo apt autoremove -y
sudo apt clean
```

### 步骤3: 部署项目

```bash
# 创建目录
mkdir -p ~/zlibrary-bot && cd ~/zlibrary-bot

# 复制项目文件（只复制必要文件）
cp -r /home/yiyu/project/workspace/zlibrary-to-notebooklm/scripts .
cp /home/yiyu/project/workspace/zlibrary-to-notebooklm/requirements.txt .
cp /home/yiyu/project/workspace/zlibrary-to-notebooklm/.env .

# 创建虚拟环境（避免系统污染）
python3 -m venv venv --system-site-packages
source venv/bin/activate

# 安装依赖（只安装必要的）
pip install --no-cache-dir python-telegram-bot python-dotenv playwright beautifulsoup4 lxml

# 安装浏览器（只安装chromium）
playwright install chromium

# 清理pip缓存
pip cache purge
```

### 步骤4: 使用轻量版Bot

```bash
# 编辑启动脚本
cat > run_lite.sh << 'STARTER'
#!/bin/bash
cd ~/zlibrary-bot
source venv/bin/activate

# 清理内存缓存
echo 3 | sudo tee /proc/sys/vm/drop_caches

# 启动轻量版Bot
python3 scripts/tg_bot_lite.py
STARTER
chmod +x run_lite.sh

# 运行
./run_lite.sh
```

### 步骤5: 自动清理脚本

```bash
# 创建清理脚本
cat > ~/zlibrary-bot/cleanup.sh << 'CLEANUP'
#!/bin/bash
# 每30分钟清理一次

# 清理下载的文件（已上传的不需要保留）
rm -f ~/Downloads/*.pdf ~/Downloads/*.epub 2>/dev/null

# 清理临时文件
rm -f /tmp/*.md /tmp/*.txt 2>/dev/null

# 清理旧日志（保留最近3天）
find ~/zlibrary-bot/logs -name "*.log" -mtime +3 -delete 2>/dev/null

# 清理系统缓存
echo 3 > /proc/sys/vm/drop_caches

# 强制垃圾回收
python3 -c "import gc; gc.collect()"
CLEANUP
chmod +x ~/zlibrary-bot/cleanup.sh

# 添加到定时任务
crontab -l > /tmp/crontab.bak 2>/dev/null || true
echo "*/30 * * * * ~/zlibrary-bot/cleanup.sh > /dev/null 2>&1" >> /tmp/crontab.bak
crontab /tmp/crontab.bak
rm /tmp/crontab.bak
```

### 步骤6: 创建systemd服务（自动重启）

```bash
cat > /tmp/zlibrary-lite.service << 'SERVICE'
[Unit]
Description=Z-Library Bot Lite (512MB Optimized)
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/zlibrary-bot
Environment=PYTHONPATH=/root/zlibrary-bot
Environment=HOME=/root

# 启动前清理内存
ExecStartPre=/bin/bash -c 'echo 3 > /proc/sys/vm/drop_caches'

# 启动轻量版Bot
ExecStart=/root/zlibrary-bot/venv/bin/python /root/zlibrary-bot/scripts/tg_bot_lite.py

# 内存限制（防止OOM）
MemoryLimit=450M

# 自动重启
Restart=always
RestartSec=30

# 日志
StandardOutput=append:/root/zlibrary-bot/logs/bot.log
StandardError=append:/root/zlibrary-bot/logs/bot-error.log

[Install]
WantedBy=multi-user.target
SERVICE

sudo mv /tmp/zlibrary-lite.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable zlibrary-lite
```

---

## 📊 性能预期

### 512MB内存表现

| 操作 | 时间 | 内存峰值 |
|------|------|---------|
| 搜索书籍 | 10-20秒 | ~150MB |
| 启动下载 | 5-10秒 | ~200MB |
| 下载书籍 | 3-5分钟 | ~400MB |
| 转换EPUB | 1-3分钟 | ~300MB |
| 上传到NotebookLM | 2-5分钟 | ~150MB |
| **全流程** | **10-15分钟** | **~450MB** |

### 1GB存储管理

```bash
# 实时监控磁盘空间
df -h

# 检查大文件
find ~/ -type f -size +10M -exec ls -lh {} \;

# 清理建议
# 1. 书籍下载后立即删除
# 2. 日志只保留3天
# 3. 定期清理系统缓存
```

---

## 🔧 故障排查

### 问题1: OOM（内存不足）

**症状：** Bot突然停止，日志显示Killed

**解决：**
```bash
# 1. 检查内存使用
free -h

# 2. 增加swap
sudo swapon --show

# 3. 重启服务
sudo systemctl restart zlibrary-lite

# 4. 限制并发（修改服务文件MemoryLimit）
```

### 问题2: 磁盘满

**症状：** 无法下载，提示No space left

**解决：**
```bash
# 1. 检查磁盘
df -h

# 2. 手动清理
rm -rf ~/Downloads/*
rm -rf /tmp/*
apt clean

# 3. 运行清理脚本
~/zlibrary-bot/cleanup.sh
```

### 问题3: 处理超时

**症状：** 下载/上传超过10分钟无响应

**解决：**
- 这是正常的，低配服务器就是慢
- 用户需要耐心等待
- 建议升级到1GB内存

---

## 💰 升级建议

如果预算允许，强烈建议升级：

| 配置 | 月费用 | 体验提升 |
|------|--------|---------|
| 512MB+1GB | $2-3 | ⚠️ 能用但慢 |
| **1GB+10GB** | **$4-5** | **✅ 推荐最低配置** |
| 2GB+20GB | $6-8 | ✅✅ 流畅运行 |

---

## ✅ 检查清单

部署前确认：
- [ ] 已添加1GB swap
- [ ] 使用精简版系统
- [ ] 安装轻量版Bot (tg_bot_lite.py)
- [ ] 配置自动清理脚本
- [ ] 设置systemd服务
- [ ] 已登录Z-Library
- [ ] 测试搜索功能
- [ ] 测试完整流程

---

**⚠️ 重要提醒：512MB+1GB是极限配置，建议尽快升级！**
