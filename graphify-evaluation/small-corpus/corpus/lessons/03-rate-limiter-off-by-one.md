# 踩坑 #03: 限流器 SC 写错 (off-by-one)

**发生时间**: 2026-05-20
**踩坑人**: ks128
**影响范围**: rate_limit_check 单元测试

## 现象
写 rate_limit_check 的 spec，SC-001 写的是：
> `rate_limit_check([1.0, 2.0, 3.0], 3, 10.0, now=4.0) == (True, [1.0, 2.0, 3.0, 4.0])`

但实现里判断是 `if len(pruned) < max_calls`，3 < 3 = False，调用被拒。**这其实是边界用例，不是 "under limit"。**

## 根因
写 SC 时凭直觉写，没手算窗口和列表长度。

## 修复
改 SC 为 `max_calls=4`：
> `rate_limit_check([1.0, 2.0, 3.0], 4, 10.0, now=4.0) == (True, [1.0, 2.0, 3.0, 4.0])`

## 经验
- SC（success criteria）涉及数字的，**写完必须手算一遍**
- 见流程：KS-PROC-001（spec review checklist）

## 关联
- 流程：process/01-spec-review-checklist.md
- 工具：spec-kit / openspec（都有 quickstart 验证）