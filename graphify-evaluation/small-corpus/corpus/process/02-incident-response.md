# 流程 #02: 事故响应流程

**编号**: KS-PROC-002
**触发时机**: P0/P1 事故发生
**目标**: 5 分钟内止血，30 分钟内开始 RCA，48 小时内出 postmortem

## 阶段

### T+0 到 T+5min: 止血
- 谁先发现谁当 incident commander（IC）
- 立即在 #incident Slack 频道开 thread
- 评估影响范围：多少用户？哪些服务？

### T+5min 到 T+30min: 缓解
- 评估：需要 rollback / feature flag / 限流？
- 通知相关 owner
- 客户支持准备话术

### T+30min 到 T+4h: 根因
- 找 on-call engineer + 事故 owner
- 看监控、日志、链路追踪
- 假设驱动排查，不要乱试

### T+24h 到 T+48h: Postmortem
- 写 blameless postmortem
- 包含：时间线、根因、影响、修复、行动项
- 行动项必须有 owner 和 deadline
- 开会过一遍，存到 `.kanban/incidents/`

## 关联
- 规范：`conventions/` 里的所有都可能在事故中暴露问题
- 工具：PagerDuty（oncall 调度）、Datadog（监控）、Slack（沟通）