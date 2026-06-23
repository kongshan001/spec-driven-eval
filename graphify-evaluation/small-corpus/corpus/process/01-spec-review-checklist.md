# 流程 #01: Spec Review Checklist

**编号**: KS-PROC-001
**触发时机**: 任何 spec.md 写完后，编码前
**责任方**: spec author + reviewer

## 必查项

### 一致性
- [ ] FR/SC/Acceptance 之间的引用一致
- [ ] FR 编号无跳号
- [ ] SC 中所有数字用例都**手算过一遍**（避免 off-by-one）

### 测试覆盖
- [ ] 每个 FR 至少有 1 个对应测试
- [ ] 边界用例显式列出（empty / boundary / clock anomaly / etc.）
- [ ] 错误路径覆盖

### 风格
- [ ] 符合 KS-CONV-001（pure function, docstring）
- [ ] 不引入新依赖（KS-CONV-004 默认不允许）
- [ ] 命名与现有模块一致

### 关联
- [ ] 引用的踩坑都在 `lessons/` 里 link 到了
- [ ] 引用的规范都在 `conventions/` 里 link 到了
- [ ] 相关流程文档都有 cross-reference

## 完成标准

每一项都 ✅ 才能进 implement phase。

## 关联
- 踩坑：`lessons/03-rate-limiter-off-by-one.md`（由此流程产生）
- 规范：`conventions/01-pure-function-style.md`
- 工具：spec-kit `/speckit.analyze`, openspec `validate`