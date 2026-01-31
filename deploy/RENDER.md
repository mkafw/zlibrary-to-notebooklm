# Render 部署配置

## 部署步骤

### 1. 准备GitHub仓库

确保代码已推送到GitHub（同上）

### 2. Render部署

1. 访问 https://render.com/
2. 点击 "New +" → "Web Service"
3. 连接你的GitHub账户
4. 选择仓库
5. 配置如下：

### 3. 配置参数

```
Name: zlibrary-bot
Environment: Python 3
Build Command: |
  pip install -r requirements.txt
  playwright install chromium
Start Command: python scripts/run_bot.py
Plan: Free
```

### 4. 环境变量

点击 "Advanced" → 添加环境变量：

```
TELEGRAM_BOT_TOKEN=你的token
ALLOWED_USER_IDS=可选
```

### 5. 创建磁盘（持久化）

免费用户没有持久化磁盘，需要定期重新登录：

- 在Render Dashboard → 你的服务 → Disks
- 添加磁盘（需要付费，$0.25/GB/月）

**免费替代方案**: 每次部署后重新登录

---

## 免费计划限制

- **运行时间**: 750小时/月（约31天）
- **休眠**: 15分钟无活动后休眠
- **唤醒**: 收到消息时会自动唤醒
- **磁盘**: 无持久化（需要重新登录）

---

## 优缺点

✅ **优点**:
- 真正的免费计划（不需要信用卡）
- GitHub集成良好
- 自动部署

❌ **缺点**:
- 免费计划会休眠
- 无持久化磁盘
- 每次部署后需要重新登录Z-Library
