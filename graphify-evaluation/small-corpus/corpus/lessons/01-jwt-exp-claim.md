# 踩坑 #01: JWT 必须设置 exp claim

**发生时间**: 2025-11-03
**踩坑人**: ks128
**影响范围**: 所有需要 token 校验的 API

## 现象
上线后用户报告 token 永久有效，3 个月前的 token 还在用，session 没法回收。

## 根因
生成 JWT 时漏了 `exp` claim。代码：
```python
payload = {"sub": user_id, "iat": now}
token = jwt.encode(payload, secret, algorithm="HS256")
```
没有过期时间。校验时 `jwt.decode` 不报错（`options={"verify_exp": False}` 是默认行为之一）。

## 修复
1. 强制设置 `exp = now + 3600`（默认 1 小时）
2. 校验时显式 `options={"require": ["exp"]}`
3. 加单测覆盖 "exp 缺失必须 raise"

## 经验
- JWT 库默认不验证 exp，**必须显式 require**
- 见规范：KS-CONV-002（认证模块必填字段）

## 关联
- 规范文件：`conventions/02-auth-required-fields.md`
- 相关代码：`src/jwt_auth.py`（已修复）
- 测试覆盖：`tests/test_jwt_auth.py::test_exp_required`