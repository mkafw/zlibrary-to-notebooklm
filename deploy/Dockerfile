FROM python:3.11-slim

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    && rm -rf /var/lib/apt/lists/*

# 创建工作目录
WORKDIR /app

# 复制项目文件
COPY requirements.txt .
COPY scripts/ ./scripts/
COPY docs/ ./docs/
COPY README.md .
COPY .env.example .env

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 安装Playwright浏览器
RUN playwright install chromium

# 创建数据目录
RUN mkdir -p /root/.zlibrary /app/logs

# 启动命令
CMD ["python3", "scripts/run_bot.py"]
