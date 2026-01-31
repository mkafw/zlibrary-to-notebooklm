# 🤖 Telegram Bot 使用指南

## 功能介绍

通过 Telegram Bot，你可以直接在聊天界面中搜索 Z-Library 书籍并自动上传到 NotebookLM，无需手动复制链接。

## 快速开始

### 1. 安装依赖

```bash
cd /home/yiyu/project/workspace/zlibrary-to-notebooklm
pip install -r requirements.txt
```

### 2. 创建 Telegram Bot

1. 在 Telegram 中搜索 `@BotFather`
2. 发送 `/newbot` 命令
3. 输入 Bot 名称（如：ZLibrary 助手）
4. 输入 Bot 用户名（必须以 bot 结尾，如：zlib_helper_bot）
5. 保存获得的 **Bot Token**（格式：123456789:ABCdefGHIjklMNOpqrSTUvwxyz）

### 3. 配置环境变量

```bash
# 复制示例配置
cp .env.example .env

# 编辑 .env 文件
nano .env
```

填入你的 Bot Token：
```
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrSTUvwxyz
ALLOWED_USER_IDS=
```

### 4. 登录 Z-Library（必需）

```bash
python3 scripts/login.py
```

按照提示完成登录，会话将自动保存。

### 5. 登录 NotebookLM（必需）

```bash
notebooklm login
```

### 6. 启动 Bot

```bash
python3 scripts/run_bot.py
```

看到以下输出表示启动成功：
```
🚀 启动 Telegram Bot...
✅ Bot Token: 123456789...
📋 允许用户: 所有用户
🤖 Bot 已启动！按 Ctrl+C 停止
```

## Bot 命令

| 命令 | 说明 | 示例 |
|------|------|------|
| `/start` | 开始使用，显示欢迎信息 | `/start` |
| `/search <关键词>` | 搜索书籍 | `/search Python编程` |
| `/help` | 显示帮助信息 | `/help` |

## 使用示例

### 搜索并下载书籍

1. **在 Telegram 中发送：**
   ```
   /search Python编程
   ```

2. **Bot 回复搜索结果：**
   ```
   ✅ 找到 10 本相关书籍
   
   搜索关键词: Python编程
   
   请点击选择要下载的书籍：
   [1. Python编程从入门到实践 (PDF)]
   [2. 流畅的Python (PDF)]
   [3. Python Cookbook (EPUB)]
   ...
   [❌ 取消]
   ```

3. **点击想要的书籍按钮**

4. **Bot 自动处理：**
   ```
   📖 Python编程从入门到实践
   
   ⬇️ 正在下载书籍...
   这可能需要几分钟，请耐心等待
   ```

5. **完成后的回复：**
   ```
   🎉 处理完成！
   
   📚 Python编程从入门到实践
   
   ✅ 下载成功
   ✅ 已上传到 NotebookLM
   
   🆔 笔记本 ID:
   abc123-def456-ghi789
   
   🔗 访问链接:
   https://notebooklm.google.com/notebook/abc123-def456-ghi789
   
   💡 现在你可以在 NotebookLM 上问：
   • "这本书的核心观点是什么？"
   • "总结主要章节内容"
   • "作者有哪些独特见解？"
   ```

## 高级配置

### 限制用户访问

如果你想限制只有特定用户可以使用 Bot：

1. 获取用户 Telegram ID：
   - 让用户给 Bot 发送 `/start`
   - 查看 Bot 控制台输出的用户 ID

2. 修改 `.env` 文件：
   ```
   ALLOWED_USER_IDS=123456789,987654321
   ```

### 后台运行 Bot

使用 `nohup` 或 `screen`：

```bash
# 使用 nohup
nohup python3 scripts/run_bot.py > bot.log 2>&1 &

# 或使用 screen
screen -S zlibrary-bot
python3 scripts/run_bot.py
# 按 Ctrl+A, D 分离会话
```

### 自动重启脚本

创建 `restart_bot.sh`：

```bash
#!/bin/bash
cd /home/yiyu/project/workspace/zlibrary-to-notebooklm
pkill -f "run_bot.py"
sleep 2
python3 scripts/run_bot.py
```

## 故障排查

### 问题：Bot 无法启动

**症状：**
```
❌ 错误: TELEGRAM_BOT_TOKEN 未设置
```

**解决：**
1. 确认 `.env` 文件存在
2. 确认文件中有 `TELEGRAM_BOT_TOKEN=your_token`
3. 重新运行 Bot

### 问题：搜索失败

**症状：**
```
❌ 搜索失败
错误: 未找到Z-Library登录会话
```

**解决：**
1. 运行 `python3 scripts/login.py` 完成登录
2. 确保 Z-Library 网站可以访问
3. 检查网络连接

### 问题：上传失败

**症状：**
```
❌ 上传到 NotebookLM 失败
```

**解决：**
1. 运行 `notebooklm --version` 确认 CLI 已安装
2. 运行 `notebooklm login` 完成登录
3. 检查 NotebookLM 网站状态

### 问题：Bot 不响应消息

**症状：** 发送命令后 Bot 没有回复

**解决：**
1. 检查 Bot 是否还在运行
2. 查看控制台是否有错误信息
3. 尝试重启 Bot

## 安全建议

1. **保护 Bot Token**：不要泄露 `.env` 文件中的 Token
2. **限制用户访问**：生产环境建议设置 `ALLOWED_USER_IDS`
3. **定期更新依赖**：`pip install --upgrade -r requirements.txt`

## 更新和维护

### 更新代码

```bash
cd /home/yiyu/project/workspace/zlibrary-to-notebooklm
git pull origin main
pip install -r requirements.txt
```

### 查看日志

```bash
# 如果使用了 nohup
tail -f bot.log

# 或者直接运行查看输出
python3 scripts/run_bot.py
```

## 技术架构

```
Telegram Bot → Z-Library Search → Download → Upload → NotebookLM
     ↑                ↓              ↓          ↓
  用户命令       Playwright      文件转换   CLI命令
```

## 贡献

欢迎提交 Issue 和 Pull Request！

---

**文档版本**: 1.0.0  
**最后更新**: 2025-01-30
