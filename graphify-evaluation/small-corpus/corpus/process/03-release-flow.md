# 流程 #03: 发布流程

**编号**: KS-PROC-003
**触发时机**: feature 完成后，PR merge 前
**节奏**: 周二、周四 各发一次（避免周五发）

## 步骤

### 1. 准备（merge 前 1 天）
- [ ] 所有 PR 都有 code review 批准
- [ ] CI 全绿（lint / test / build）
- [ ] CHANGELOG 更新
- [ ] Release notes 写好

### 2. 发布当天
- [ ] 起 release branch
- [ ] 跑 staging smoke test
- [ ] Deploy to production（canary 10% → 50% → 100%）
- [ ] 监控 dashboard 看 30 分钟
- [ ] 全量推完

### 3. 收尾
- [ ] Tag release
- [ ] 通知团队
- [ ] Close 相关 milestone

## 回滚

任何阶段出问题，立即回滚：
```bash
kubectl rollout undo deployment/<service>
```

## 关联
- 规范：`conventions/` 全部适用
- 工具：GitHub Actions（CI/CD）、ArgoCD（deploy）、Datadog（监控）