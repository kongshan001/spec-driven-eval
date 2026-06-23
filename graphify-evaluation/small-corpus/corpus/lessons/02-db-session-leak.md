# 踩坑 #02: 数据库 Session 必须 try/finally close

**发生时间**: 2025-11-15
**踩坑人**: ks128
**影响范围**: 长时间运行的后台 worker

## 现象
跑 24 小时后 worker 报 `QueuePool limit of size 10 overflow 10 reached, connection timed out`。连接池耗尽，DB 拒绝新连接。

## 根因
有个 try 块里 raise 异常，Session 永远没 close：
```python
def process(data):
    session = Session()
    result = session.query(...)
    if data.flag:
        raise ValueError(...)  # Session 泄漏
    session.close()  # 不执行
```

## 修复
1. 全部用 `with` (context manager) 替代手动 open/close
2. 静态扫描工具加规则：检测裸 `session = Session()` 不用 with 的
3. 加集成测试模拟连接池耗尽

## 经验
- SQLAlchemy Session 不会自动 close，**显式管理或用 context manager**
- 排查连接泄漏时看 `pg_stat_activity` 里 `state = 'idle'`

## 关联
- 规范：KS-CONV-005（资源必须用 context manager）
- 工具：`src/db/session.py`（新封装）