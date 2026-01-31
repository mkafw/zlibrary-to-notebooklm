# Railway 部署配置

## 部署步骤

### 1. 准备GitHub仓库

```bash
# 在项目目录初始化git
cd /home/yiyu/project/workspace/zlibrary-to-notebooklm
git init
git add .
git commit -m "Initial commit: Telegram Bot for Z-Library to NotebookLM"

# 创建GitHub仓库并推送
git remote add origin https://github.com/YOUR_USERNAME/zlibrary-telegram-bot.git
git push -u origin main
```

### 2. Railway部署

1. 访问 https://railway.app/
2. 点击 "Start a New Project"
3. 选择 "Deploy from GitHub repo"
4. 选择你的仓库
5. 点击 "Add Variables"
   - 添加 `TELEGRAM_BOT_TOKEN`
   - 添加 `ALLOWED_USER_IDS` (可选)
6. 等待部署完成

### 3. 登录Z-Library（重要）

Railway控制台 → 你的项目 → 点击服务 → 选择 "Shell"

```bash
# 在Railway shell中执行
python scripts/login.py
# 按提示完成登录
```

### 4. 完成！

Bot现在运行在Railway上，24/7在线！

---

## 费用说明

- **免费额度**: $5/月
- **实际消耗**: 约 $3-4/月 (取决于使用量)
- **超出后**: 需要添加支付方式

---

## 配置建议

### 环境变量设置

在Railway Dashboard → Variables 中添加：

```
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjkl...
ALLOWED_USER_IDS=123456789
```

### 持久化存储

Z-Library的登录会话需要持久化：

1. 在Railway Dashboard点击 "New"
2. 选择 "Database" → "Add Volume"
3. 挂载到 `/root/.zlibrary`

---

## 优缺点

✅ **优点**:
- 一键从GitHub部署
- 支持Playwright浏览器
- 自动HTTPS
- 免费额度足够

❌ **缺点**:
- 免费账户可能休眠（需要定期ping）
- 需要添加支付方式才能持续运行
- 磁盘空间有限
