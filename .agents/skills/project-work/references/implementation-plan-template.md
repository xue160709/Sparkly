# Change TODO Template

仅在 `project-work` 维护 `changes/active/<change-id>/TODO.md` 时读取。TODO 按可观察结果组织，不按文件、Agent 或专业拆分；完成定义只引用 Acceptance 与 Design Invariants，不复制正文。

```markdown
# TODO

- [ ] `T-001` <用户或系统可观察的完整结果>
  - covers: `AC-<DOMAIN>-001`
  - preserves: `DI-<DOMAIN>-001`
  - depends: 无 | `T-000`
  - done: <完成后真实成立的结果，不写文件清单>
  - verify: <测试、集成、UI、性能或人工证据>
  - evidence: pending

## 验证记录

- `T-001`
  - change_revision: `<n>`
  - verified_commit: `<sha>` | uncommitted diff `<hash/说明>`
  - command: `<实际命令>`
  - exit_code: `<n>`
  - evidence: `<test-results/... 或摘要>`
  - date: `YYYY-MM-DD`
  - remaining_risk: 无 | <真实风险>

## 未完成与后续

- [ ] `T-<NNN>` <明确延后结果> — 原因 / 依赖 / 对 Acceptance 的影响
```

完成标准：开发者只看 change 的 Product、Design、TODO 和关联 Acceptance 就能继续；TODO 不含 owner、allowlist、deny、预判文件范围或 Agent 状态，未实现、阻塞与后续项不依赖聊天上下文。
