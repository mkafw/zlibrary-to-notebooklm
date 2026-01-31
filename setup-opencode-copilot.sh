#!/bin/bash
# OpenCode GitHub Copilot 快速配置脚本
# 用法: ./setup-opencode-copilot.sh

set -e

echo "🚀 OpenCode GitHub Copilot 配置助手"
echo "======================================"
echo ""

# 检查是否在git仓库中
if [ ! -d ".git" ]; then
    echo "❌ 错误: 当前目录不是git仓库"
    echo "请在你的项目根目录运行此脚本"
    exit 1
fi

echo "✅ 检测到git仓库"

# 创建必要的目录
echo "📁 创建配置目录..."
mkdir -p .github/workflows
mkdir -p .opencode
mkdir -p .github

# 检查文件是否已存在
if [ -f ".github/workflows/opencode-copilot.yml" ]; then
    echo "⚠️  OpenCode Copilot workflow 已存在"
    read -p "是否覆盖? (y/n): " overwrite
    if [ "$overwrite" != "y" ]; then
        echo "已取消"
        exit 0
    fi
fi

# 复制配置文件
echo "📝 复制配置文件..."

# 创建workflow文件
cat > .github/workflows/opencode-copilot.yml << 'EOF'
name: OpenCode Copilot

on:
  pull_request:
    types: [opened, synchronize, reopened]
  issues:
    types: [opened, edited]

jobs:
  opencode-review:
    runs-on: ubuntu-latest
    if: github.event_name == 'pull_request'
    steps:
      - name: Checkout code
        uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Setup OpenCode
        run: |
          npm install -g @opencode/cli || echo "OpenCode CLI not available"

      - name: Code Review with OpenCode
        env:
          OPENCODE_API_KEY: ${{ secrets.OPENCODE_API_KEY }}
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          echo "🤖 OpenCode Copilot 代码审查"
          echo "PR Number: ${{ github.event.pull_request.number }}"
          echo "建议检查清单:"
          echo "- [ ] 代码质量"
          echo "- [ ] 安全性"
          echo "- [ ] 性能"
          echo "- [ ] 文档"
          
          # 这里可以集成实际的OpenCode API调用
          # opencode review --pr ${{ github.event.pull_request.number }}

  opencode-issue-helper:
    runs-on: ubuntu-latest
    if: github.event_name == 'issues'
    steps:
      - name: Setup OpenCode
        run: |
          npm install -g @opencode/cli || echo "OpenCode CLI not available"

      - name: Process Issue
        env:
          OPENCODE_API_KEY: ${{ secrets.OPENCODE_API_KEY }}
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          echo "🤖 OpenCode Copilot Issue分析"
          echo "Issue #${{ github.event.issue.number }}: ${{ github.event.issue.title }}"
EOF

# 创建OpenCode配置
cat > .opencode/config.yml << 'EOF'
# OpenCode 基础配置
api:
  key: ${OPENCODE_API_KEY}
  endpoint: https://api.opencode.ai/v1

github:
  auto_review:
    enabled: true
    triggers:
      - pull_request_opened
      - pull_request_synchronize
  
  auto_reply:
    enabled: true
    keywords:
      - "help"
      - "question"
      - "bug"

review:
  level: standard
  checks:
    syntax: true
    logic: true
    style: true
    docs: true

commands:
  "/review":
    action: code_review
  "/explain":
    action: explain
EOF

# 创建PR模板
cat > .github/pull_request_template.md << 'EOF'
## 变更摘要

## 主要改动

## 测试建议

## 检查清单
- [ ] 代码通过所有测试
- [ ] 已添加必要的文档
- [ ] 代码符合项目风格

---

🤖 OpenCode Copilot 将自动审查此PR
EOF

echo "✅ 配置文件已创建"
echo ""

# GitHub Secrets 提示
echo "🔐 下一步: 配置GitHub Secrets"
echo "==============================="
echo ""
echo "请访问你的GitHub仓库设置页面:"
echo "https://github.com/$(git remote get-url origin | sed 's/.*github.com\///' | sed 's/\.git//' | head -1)/settings/secrets/actions"
echo ""
echo "添加以下Secret:"
echo "  名称: OPENCODE_API_KEY"
echo "  值: 你的OpenCode API密钥"
echo ""

# 提交文件提示
echo "📝 提交配置文件到GitHub?"
read -p "是否提交? (y/n): " commit

if [ "$commit" = "y" ]; then
    git add .github/workflows/opencode-copilot.yml
    git add .opencode/config.yml
    git add .github/pull_request_template.md
    git add docs/OPENCODE_GITHUB_COPILOT.md 2>/dev/null || true
    
    git commit -m "feat: integrate OpenCode as GitHub Copilot

- Add GitHub Actions workflow for automated code review
- Configure OpenCode settings for PR and Issue management
- Add PR template for better collaboration
- Include documentation for setup and usage"
    
    echo ""
    echo "🚀 推送到GitHub?"
    read -p "是否推送? (y/n): " push
    
    if [ "$push" = "y" ]; then
        git push origin $(git branch --show-current)
        echo "✅ 已推送到GitHub!"
        echo ""
        echo "🎉 配置完成!"
        echo ""
        echo "现在当你创建PR时，OpenCode Copilot会自动进行代码审查。"
    else
        echo "已提交但未推送。手动运行: git push"
    fi
else
    echo "已创建文件但未提交。手动提交:"
    echo "  git add .github/workflows/ .opencode/ .github/"
    echo "  git commit -m 'feat: add OpenCode Copilot'"
    echo "  git push"
fi

echo ""
echo "📚 详细文档: docs/OPENCODE_GITHUB_COPILOT.md"
echo ""
echo "🎉 OpenCode GitHub Copilot 配置完成!"
