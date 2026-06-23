# 规范 #05: 资源必须用 context manager

**编号**: KS-CONV-005
**适用范围**: DB Session / 文件 / 网络连接 / 锁
**状态**: 强制（来自踩坑 #02）

## 原则

任何需要 close / release / unlock 的资源，必须用 `with` 语句（或等价 context manager）：

```python
# ✅ 正确
with Session() as session:
    session.query(...)

# ❌ 错误
session = Session()
session.query(...)
session.close()  # 异常时不执行 → 泄漏
```

## 检查清单

- [ ] DB Session: `with Session() as session:`
- [ ] 文件: `with open(path) as f:`
- [ ] 锁: `with lock:`
- [ ] HTTP 连接: `with httpx.Client() as c:`

## 关联
- 踩坑：`lessons/02-db-session-leak.md`
- 例子：`src/db/session.py`