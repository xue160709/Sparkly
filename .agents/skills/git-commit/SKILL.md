---
name: git-commit
description: "用户明确要求提交时使用：「提交一下」「commit 吧」「把这些改动提交了」。核对范围、按逻辑分组暂存并创建 Conventional Commit。"
---

# 基于约定式提交的 Git 提交

## 概述

依据 Conventional Commits 规范创建标准化、语义化的 git 提交。通过分析实际 diff 确定合适的 type、scope 与说明。

## 约定式提交格式

```
<type>[可选 scope]: <description>

[可选正文]

[可选脚注]
```

## 提交类型（Type）

| Type       | 用途                           |
| ---------- | ------------------------------ |
| `feat`     | 新功能                         |
| `fix`      | 缺陷修复                       |
| `docs`     | 仅文档                         |
| `style`    | 格式/样式（无逻辑变更）        |
| `refactor` | 重构（非新功能/非修复）        |
| `perf`     | 性能优化                       |
| `test`     | 新增/更新测试                  |
| `build`    | 构建系统或依赖                 |
| `ci`       | CI 或配置变更                  |
| `chore`    | 杂项/维护                      |
| `revert`   | 回滚某次提交                   |

## 破坏性变更（Breaking Changes）

```
# 在 type/scope 后加感叹号
feat!: remove deprecated endpoint

# 或使用 BREAKING CHANGE 脚注
feat: allow config to extend other configs

BREAKING CHANGE: `extends` key behavior changed
```

## 工作流

### 1. 分析 Diff

```bash
# 若已有暂存，使用已暂存的 diff
git diff --staged

# 若未暂存任何内容，使用工作区 diff
git diff

# 同时查看状态
git status --porcelain
```

### 2. 暂存文件（如需要）

若当前没有暂存，或希望按逻辑分组提交，显式指定目标文件路径（在非交互式 Agent 终端中不使用 `git add -p` 等交互命令，避免等待标准输入挂起；同时保护用户未授权混入的无关脏改动 ⟵ 边界2）：

```bash
# 显式暂存本次逻辑变更涉及的文件
git add path/to/file1 path/to/file2
```

**严禁提交密钥或敏感凭据**（如 `.env`、`credentials.json`、私钥等 ⟵ 边界3）。

### 3. 生成提交说明

分析 diff 后确定：

- **Type**：属于哪一类变更？
- **Scope**：影响哪个区域/模块？
- **Description**：一行概括改了什么（现在时、祈使语气，少于 72 字符）
- **Change 关联（可选）**：若对应 active change，可在脚注记录 `Refs: <change-id>`；change 收工进入 `delivered` 时将本次 commit SHA 提供给 `product-spec` 回填 `impl_commit`。

### 4. 执行提交

```bash
# 单行
git commit -m "<type>[scope]: <description>"

# 多行（使用多段 -m，避免子 shell 命令替换）
git commit -m "<type>[scope]: <description>" -m "<可选正文>" -m "<可选脚注>"
```

## 最佳实践

- 每次提交只包含一个逻辑上的变更
- 现在时：写「add」而非「added」
- 祈使语气：写「fix bug」而非「fixes bug」
- 关联工单或变更：`Refs: chg-YYYYMMDD-slug`、`Closes #123`
- 标题行尽量控制在 72 字符以内

## Git 安全约定

- 不修改 `git config`（⟵ 边界3）
- 未经用户当轮明确授权，不执行破坏性或远端操作（如 `--force`、`reset --hard`、`git push` ⟵ 边界3）
- 除非用户明确要求，不使用 `--no-verify` 跳过钩子（⟵ 边界3、边界5）
- 不向 `main`/`master` 强推（⟵ 边界3）
- 若因钩子导致提交失败，修复问题后**新建提交**（不用 `--amend` 覆盖历史提交）
