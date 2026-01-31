# 🚀 Telegram Bot 快速启动指南

## 5分钟快速配置

### 步骤1: 安装依赖 (1分钟)
```bash
cd /home/yiyu/project/workspace/zlibrary-to-notebooklm
pip install python-telegram-bot python-dotenv
```

### 步骤2: 创建Telegram Bot (2分钟)
1. 在 Telegram 中打开 `@BotFather`
2. 发送 `/newbot`
3. 输入 Bot 名称
4. 输入 Bot 用户名（必须以 bot 结尾）
5. **复制获得的 Token** (格式: `123456789:ABCdef...`)

### 步骤3: 配置环境变量 (1分钟)
```bash
# 编辑 .env 文件
nano /home/yiyu/project/workspace/zlibrary-to-notebooklm/.env
```

填入：
```
TELEGRAM_BOT_TOKEN=你的token
ALLOWED_USER_IDS=
```

### 步骤4: 登录Z-Library (已有可跳过)
```bash
python3 scripts/login.py
# 按提示在浏览器中登录
```

### 步骤5: 启动Bot (1分钟)
```bash
python3 scripts/run_bot.py
```

看到 `🤖 Bot 已启动！` 即表示成功！

## 使用方法

在Telegram中给你的Bot发送：
```
/search Python编程
```

然后从搜索结果中选择书籍即可！

## 项目文件说明

| 文件 | 功能 |
|------|------|
| `scripts/search.py` | 通过关键词搜索Z-Library书籍 |
| `scripts/tg_bot.py` | Telegram Bot核心功能 |
| `scripts/config.py` | 配置管理 |
| `scripts/run_bot.py` | Bot启动脚本 |
| `docs/TELEGRAM_BOT.md` | 详细文档 |

## 故障排查

### Bot无法启动
```bash
# 检查配置
python3 scripts/config.py
```

### 搜索失败
- 确认已运行 `login.py`
- 检查Z-Library网站可访问性

### 上传失败
- 确认 `notebooklm login` 已完成
- 检查NotebookLM CLI安装

---

📚 详细文档: [docs/TELEGRAM_BOT.md](docs/TELEGRAM_BOT.md)
