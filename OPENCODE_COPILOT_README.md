# 🤖 OpenCode GitHub Copilot

让你的GitHub仓库拥有AI代码审查助手！

## 🚀 一分钟快速配置

```bash
# 在项目根目录运行
./setup-opencode-copilot.sh
```

或者手动配置：

```bash
# 1. 复制配置文件
cp .github/workflows/opencode-copilot.yml.example .github/workflows/opencode-copilot.yml

# 2. 提交到GitHub
git add .github/workflows/ .opencode/
git commit -m "feat: add OpenCode Copilot"
git push

# 3. 在GitHub设置中添加Secret
# Settings → Secrets → New repository secret
# Name: OPENCODE_API_KEY
# Value: 你的OpenCode API密钥
```

## ✨ 功能特性

### 自动代码审查
- 创建PR时自动审查
- 检查代码质量、安全性、性能
- 自动发布审查评论

### PR命令
在PR评论中输入：
- `/review` - 手动触发审查
- `/explain` - 解释代码逻辑
- `/fix` - 获取修复建议

### Issue助手
- 自动分析Issue内容
- 提供解决方案建议
- 链接相关文档

## 📁 配置文件

| 文件 | 说明 |
|------|------|
| `.github/workflows/opencode-copilot.yml` | GitHub Actions工作流 |
| `.opencode/config.yml` | OpenCode配置 |
| `.github/pull_request_template.md` | PR模板 |
| `docs/OPENCODE_GITHUB_COPILOT.md` | 详细文档 |

## 🔧 自定义配置

编辑 `.opencode/config.yml`：

```yaml
review:
  level: detailed  # 审查详细程度
  checks:
    security: true
    performance: true
```

## 🔒 安全

- API密钥存储在GitHub Secrets中
- 永远不会暴露在代码里
- 遵循最小权限原则

## 📚 详细文档

查看完整文档：[docs/OPENCODE_GITHUB_COPILOT.md](docs/OPENCODE_GITHUB_COPILOT.md)

---

**🎉 配置完成后，每次PR都会获得AI智能审查！**
