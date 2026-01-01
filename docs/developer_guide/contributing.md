# 贡献指南

感谢您对 SciVis Pro 的兴趣！我们欢迎各种形式的贡献。

## 如何贡献

### 报告问题

1. 在 GitHub Issues 中搜索是否已有相关问题
2. 如果没有，创建新 Issue
3. 提供：
   - 问题描述
   - 复现步骤
   - 预期行为
   - 实际行为
   - 环境信息

### 提交代码

1. Fork 仓库
2. 创建功能分支：`git checkout -b feature/my-feature`
3. 提交更改：`git commit -m "Add my feature"`
4. 推送到分支：`git push origin feature/my-feature`
5. 创建 Pull Request

### 编写文档

- 改进现有文档
- 添加新文档
- 翻译文档

### 测试

- 编写单元测试
- 测试新功能
- 报告测试问题

## 开发环境设置

### 1. 克隆仓库

```bash
git clone https://github.com/scivispro/scivis-pro.git
cd scivis-pro
```

### 2. 安装依赖

```bash
poetry install
```

或

```bash
pip install -r requirements.txt
```

### 3. 安装开发依赖

```bash
pip install -r requirements-dev.txt
```

### 4. 运行测试

```bash
pytest
```

## 代码规范

### Python 代码风格

- 遵循 PEP 8
- 使用类型注解
- 编写文档字符串

### 提交信息

使用清晰的提交信息：

```
feat: 添加新功能
fix: 修复 bug
docs: 文档更新
style: 代码格式
refactor: 重构
test: 测试
chore: 构建/工具
```

## Pull Request 流程

1. **确保测试通过**：`pytest`
2. **确保代码风格**：`black .` 和 `flake8`
3. **更新文档**：如有必要
4. **创建 PR**：提供清晰的描述

## 代码审查

- 所有 PR 需要审查
- 保持友好的讨论氛围
- 及时响应反馈

## 许可证

贡献的代码将使用项目相同的许可证。

## 行为准则

- 保持尊重和友好
- 欢迎不同观点
- 专注于建设性讨论

## 联系方式

- GitHub Issues
- 邮件：dev@scivispro.com

