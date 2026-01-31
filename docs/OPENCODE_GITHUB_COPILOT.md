# OpenCode GitHub Copilot 配置指南

## 🚀 快速开始

### 1. 获取OpenCode API密钥

1. 访问 [OpenCode官网](https://opencode.ai)
2. 注册/登录账号
3. 进入 Settings → API Keys
4. 生成新的API密钥

### 2. 配置GitHub Secrets

在你的GitHub仓库中：

```bash
Settings → Secrets and variables → Actions → New repository secret
```

添加以下secrets：

| Secret Name | Value | 说明 |
|-------------|-------|------|
| `OPENCODE_API_KEY` | 你的API密钥 | OpenCode访问密钥 |
| `GITHUB_TOKEN` | ${{ secrets.GITHUB_TOKEN }} | 自动提供 |

### 3. 启用GitHub Actions

确保仓库Settings中：
- `Settings → Actions → General`
- 选择 "Allow all actions and reusable workflows"

### 4. 提交配置文件

```bash
git add .github/workflows/opencode-copilot.yml
git add .opencode/config.yml
git add .github/pull_request_template.md
git commit -m "feat: add OpenCode GitHub Copilot integration"
git push
```

---

## 🎯 功能说明

### 自动代码审查

**触发条件**：
- 创建新的Pull Request
- 推送新的commit到PR

**OpenCode会检查**：
- ✅ 代码质量和最佳实践
- ✅ 潜在的安全问题
- ✅ 性能优化建议
- ✅ 代码风格一致性
- ✅ 文档完整性

### PR命令

在PR评论中输入以下命令：

| 命令 | 功能 |
|------|------|
| `/review` | 手动触发代码审查 |
| `/fix` | 请求自动修复建议 |
| `/explain` | 解释复杂代码逻辑 |
| `/test` | 生成测试建议 |
| `/docs` | 检查文档完整性 |

### Issue自动回复

**触发条件**：
- 新Issue包含关键词（help/question/bug等）

**OpenCode会**：
- 分析问题内容
- 提供解决方案建议
- 链接相关文档

---

## ⚙️ 自定义配置

### 修改 `.opencode/config.yml`

```yaml
# 调整审查严格程度
review:
  level: standard  # brief | standard | detailed

# 添加自定义命令
commands:
  "/deploy":
    action: deployment_check
    
# 配置忽略文件
review:
  ignore:
    - "tests/**"      # 忽略测试文件
    - "docs/**"       # 忽略文档
```

### 调整触发条件

编辑 `.github/workflows/opencode-copilot.yml`：

```yaml
on:
  pull_request:
    types: [opened]  # 只在PR创建时触发
    paths:
      - 'src/**'     # 只审查特定路径
```

---

## 🔒 安全建议

1. **保护API密钥**
   - 永远不要把 `OPENCODE_API_KEY` 提交到代码
   - 只使用GitHub Secrets

2. **限制权限**
   - 只给Actions必要的权限
   - 定期检查workflow权限

3. **审查范围**
   - 配置 `ignore` 忽略敏感文件
   - 不要审查配置文件

---

## 🐛 故障排查

### Actions没有运行

**检查**：
```bash
# 1. 确认workflow文件路径正确
.github/workflows/opencode-copilot.yml

# 2. 检查Actions是否启用
Settings → Actions → General

# 3. 查看Actions日志
Actions 标签页
```

### API Key错误

**症状**：`Error: OpenCode API authentication failed`

**解决**：
1. 检查Secret是否正确设置
2. 确认API Key未过期
3. 重新生成API Key

### 评论没有发布

**症状**：审查完成但没有评论

**解决**：
1. 检查 `GITHUB_TOKEN` 权限
2. 查看Actions日志中的错误
3. 确认PR没有被锁定

---

## 💡 高级用法

### 多语言支持

OpenCode自动识别语言并应用相应规则：

```yaml
languages:
  python:
    linter: flake8
    formatter: black
    
  javascript:
    linter: eslint
    formatter: prettier
```

### 自定义审查规则

```yaml
review:
  custom_rules:
    - name: "Security Check"
      pattern: "password|token|key"
      severity: error
      
    - name: "TODO Check"
      pattern: "TODO|FIXME|XXX"
      severity: warning
```

### 与CI/CD集成

```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Run tests
        run: pytest
        
      - name: OpenCode Review
        if: failure()
        run: |
          # 测试失败时请求OpenCode分析
          opencode analyze --test-failures
```

---

## 📚 相关资源

- [OpenCode官方文档](https://docs.opencode.ai)
- [GitHub Actions文档](https://docs.github.com/actions)
- [GitHub Apps vs Actions](https://docs.github.com/developers)

---

## 🤝 贡献

欢迎提交改进建议！

---

**🎉 配置完成后，每次PR都会自动获得OpenCode的智能审查！**
