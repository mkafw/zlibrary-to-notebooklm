# 🚀 GitHub + 云平台部署指南

**推荐：通过GitHub直接部署到Railway或Render，零服务器管理经验也能轻松搞定！**

---

## 📊 平台对比（GitHub集成）

| 平台 | GitHub集成 | 费用 | 推荐度 | 适合场景 |
|------|-----------|------|--------|---------|
| **Railway** ⭐⭐⭐ | ✅ 一键导入 | $5/月免费额度 | ⭐ 最推荐 | 长期稳定运行 |
| **Render** ⭐⭐ | ✅ 一键导入 | 750小时/月免费 | ⭐ 推荐 | 轻量使用 |
| **Fly.io** ⭐⭐ | ⚠️ GitHub Actions | 约$2-3/月 | ⭐ 可选 | 技术爱好者 |
| **Heroku** | ✅ 一键导入 | 无免费计划 | ❌ 不推荐 | 付费用户 |

**结论**：首选 **Railway**，其次 **Render**

---

## 🎯 方案一：Railway部署（强烈推荐）

### ✅ 为什么选Railway？
- 🚀 一键从GitHub导入
- 💰 $5/月免费额度足够用
- 🔄 自动部署（push代码后自动更新）
- 🌐 支持Playwright浏览器
- 🔒 自动HTTPS

### 部署步骤

#### Step 1: 推送代码到GitHub（5分钟）

```bash
cd /home/yiyu/project/workspace/zlibrary-to-notebooklm

# 初始化git仓库
git init

# 添加所有文件
git add .

# 提交
git commit -m "feat: add Telegram Bot support for Z-Library search and NotebookLM upload"

# 在GitHub创建新仓库，然后：
git remote add origin https://github.com/你的用户名/zlibrary-telegram-bot.git
git branch -M main
git push -u origin main
```

#### Step 2: Railway部署（3分钟）

1. 访问 https://railway.app/
2. 点击 "New Project"
3. 选择 "Deploy from GitHub repo"
4. 选择你的仓库 `你的用户名/zlibrary-telegram-bot`
5. 等待自动部署

#### Step 3: 配置环境变量（2分钟）

点击项目 → "Variables" → "New Variable"：

```
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrSTUvwxyz
ALLOWED_USER_IDS=你的Telegram ID
```

获取Telegram ID：给Bot发消息，然后在日志中查看。

#### Step 4: 登录Z-Library（重要！5分钟）

由于Z-Library需要登录才能下载，你需要在Railway容器中登录：

1. 在Railway Dashboard点击你的服务
2. 点击 "Shell" 标签
3. 运行：

```bash
python scripts/login.py
```

4. **注意**：Railway没有浏览器，你需要：
   - 在本地登录一次
   - 复制 `~/.zlibrary/storage_state.json` 内容
   - 在Railway中创建这个文件

**更简单的方法**：在本地登录后，将session文件提交到仓库（加密存储）。

#### Step 5: 完成！

现在Bot已经在Railway上24/7运行了！

### Railway费用说明

- **免费额度**: $5/月
- **实际消耗**: 约 $2-3/月
- **超出后**: 需要添加信用卡
- **建议**: 每月初检查使用情况

### Railway优缺点

✅ **优点**:
- 部署超级简单
- 免费额度够用
- 支持持久化存储
- 自动SSL证书

❌ **缺点**:
- 免费账户15分钟无活动会休眠（首次访问需等待唤醒）
- 需要添加信用卡验证才能持续运行
- 磁盘空间限制（1GB）

---

## 🎯 方案二：Render部署（完全免费）

### ✅ 为什么选Render？
- 💯 真正免费（不需要信用卡）
- 🚀 支持GitHub自动部署
- 🔄 750小时/月（足够用）

### 部署步骤

#### Step 1: 准备GitHub仓库（同上）

#### Step 2: Render部署（5分钟）

1. 访问 https://render.com/
2. 点击 "New +" → "Web Service"
3. 连接GitHub账户，选择仓库
4. 填写配置：

```
Name: zlibrary-bot
Environment: Python 3
Build Command: |
  pip install -r requirements.txt
  playwright install chromium
Start Command: python scripts/run_bot.py
Instance Type: Free
```

5. 点击 "Advanced" 添加环境变量：

```
TELEGRAM_BOT_TOKEN=你的token
ALLOWED_USER_IDS=你的ID
```

6. 点击 "Create Web Service"

#### Step 3: 处理持久化（Render的限制）

**问题**：Render免费计划没有持久化磁盘，每次部署后Z-Library登录会失效。

**解决方案**：

1. **方法A：使用外部存储**（推荐）
   - 使用Redis或数据库保存session
   - 需要额外开发

2. **方法B：手动重新登录**（简单）
   - 每次部署后在Render Shell中重新运行 `python scripts/login.py`

3. **方法C：付费升级**（$7/月）
   - 升级后获得持久化磁盘

### Render优缺点

✅ **优点**:
- 真正免费，无需信用卡
- 足够稳定
- GitHub集成好

❌ **缺点**:
- 15分钟无活动会休眠
- 免费计划无持久化磁盘
- 唤醒需要几秒钟

---

## 📋 快速选择指南

### 如果你是：

**学生/个人用户，想要免费方案** → 选 **Render**
- 不需要信用卡
- 免费额度够用
- 能忍受偶尔休眠

**想要稳定长期运行** → 选 **Railway**
- 更稳定
- 有持久化存储
- 需要信用卡验证

**有信用卡，预算$5-10/月** → 选 **Railway付费版** 或 **VPS**
- 不休眠
- 性能更好

---

## 🔧 保持Bot活跃的方案

### 问题：免费平台会休眠

如果15-30分钟没有消息，Bot会进入休眠状态，下次访问需要等待几秒钟唤醒。

### 解决方案：Keep-Alive

#### 方案A：外部Ping服务（推荐）

使用UptimeRobot（免费）：

1. 访问 https://uptimerobot.com/
2. 注册账号
3. 添加Monitor：
   - Type: HTTP(s)
   - URL: 你的Railway/Render URL
   - Interval: 5分钟
4. 这样每5分钟会ping一次，保持活跃

#### 方案B：自建Ping（如果你有自己的服务器）

```bash
# 在你的服务器上添加定时任务
crontab -e

# 添加：每10分钟ping一次
*/10 * * * * curl -s https://你的railway-app-url.railway.app > /dev/null
```

---

## 🚀 一键部署脚本

为了简化部署，我创建了配置文件：

### Railway配置
```bash
# railway.toml 已创建
# 包含Playwright依赖和启动命令
```

### Render配置
```bash
# 直接在Dashboard配置
# 无需额外文件
```

---

## 📊 成本对比

| 方案 | 月费用 | 稳定性 | 推荐度 |
|------|--------|--------|--------|
| Railway免费 | $0 | ⭐⭐⭐ | ⭐⭐⭐ |
| Railway付费 | $5+ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Render免费 | $0 | ⭐⭐ | ⭐⭐⭐ |
| VPS (1核1G) | $5 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

---

## ✅ 部署完成后的检查清单

- [ ] 代码已推送到GitHub
- [ ] 平台(Railway/Render)已连接GitHub
- [ ] 环境变量 `TELEGRAM_BOT_TOKEN` 已设置
- [ ] Z-Library已登录（session有效）
- [ ] Bot在Telegram中响应 `/start`
- [ ] 测试搜索功能 `/search Python`
- [ ] 测试完整流程（搜索→下载→上传）
- [ ] 配置了Keep-Alive（可选）

---

## 🆘 常见问题

### Q: Railway提示 "Build Failed"
**A**: 检查 `railway.toml` 文件是否存在，Playwright依赖是否正确安装。

### Q: Render提示 "Application Error"
**A**: 检查启动命令是否正确：`python scripts/run_bot.py`

### Q: Bot不响应消息
**A**: 
1. 检查环境变量是否正确设置
2. 查看平台日志（Logs标签）
3. 确认Bot Token有效（在@BotFather检查）

### Q: 搜索失败 "未找到Z-Library登录会话"
**A**: 需要在平台Shell中重新登录Z-Library，或复制本地session文件。

---

## 🎉 推荐部署流程

**首次部署**：
1. 推送到GitHub
2. 选择 **Railway**
3. 配置环境变量
4. 登录Z-Library（复制session）
5. 完成！

**后续更新**：
1. 本地修改代码
2. `git push`
3. Railway自动重新部署
4. 无需其他操作

---

**选择 Railway 开始部署吧！** 🚀
