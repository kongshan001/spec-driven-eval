# 规范 #01: Pure Function 风格

**编号**: KS-CONV-001
**适用范围**: 所有新增的 src/ 下的工具模块
**状态**: 强制

## 要求

1. **函数必须是 pure**：无副作用、无 I/O、无全局状态修改
2. **输入不变性**：不能修改传入的 list / dict
3. **顶层 def，不许 class**（除非确实需要 OOP）
4. **docstring 必须有 Args / Returns / Raises 三段**

## 例子

✅ 正确：
```python
def median(numbers):
    """Return the median of a list of numbers.
    Args: numbers: list of numbers
    Returns: float (median value)
    Raises: ValueError if list is empty
    """
    if not numbers:
        raise ValueError("empty list")
    ...
```

❌ 错误：
```python
class MedianCalculator:
    def __init__(self):
        self.cache = {}  # 状态！
    
    def median(self, numbers):
        self.cache[id(numbers)] = ...  # 副作用！
```

## 检查方式

- Code review 时人工检查
- 跑 `pytest tests/` 时看覆盖率
- 静态扫描（TODO）

## 关联
- 流程：`process/01-spec-review-checklist.md`（spec 阶段引用此规范）
- 例子：`src/median.py`, `src/gaussian_noise.py`