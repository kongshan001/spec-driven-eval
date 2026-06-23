# 规范 #02: 认证模块必填字段

**编号**: KS-CONV-002
**适用范围**: 所有 JWT / OAuth / session 相关代码
**状态**: 强制（来自踩坑 #01）

## 必填 JWT Claims

| 字段 | 类型 | 必填 | 默认 | 说明 |
|------|------|------|------|------|
| `sub` | str | ✓ | — | 用户 ID |
| `iat` | int | ✓ | now | 签发时间（unix 秒）|
| `exp` | int | ✓ | now + 3600 | 过期时间 |
| `aud` | str | ✓ | — | 目标 audience |

## 必填校验

校验时必须显式 require：
```python
jwt.decode(token, secret, algorithms=["HS256"],
            options={"require": ["sub", "iat", "exp", "aud"]})
```

## 密码哈希

- 必须 `bcrypt` 或 `argon2`，**禁止 md5/sha1**
- cost factor: bcrypt rounds >= 12, argon2 memory >= 64MB
- 永远不写日志

## 关联
- 踩坑：`lessons/01-jwt-exp-claim.md`
- 例子：`src/jwt_auth.py`