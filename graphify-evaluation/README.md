# Graphify 评估

> 评估对象：[safishamsi/graphify](https://github.com/safishamsi/graphify) v0.8.46
> 评估问题：能否将"项目踩坑经验 + 规范 + 业务流程文档"整合进知识图谱，并支持快速检索？

## 子目录

| 目录 | 内容 | 时间 | 状态 |
|---|---|---|---|
| [`small-corpus/`](small-corpus/) | 9 文件人造语料（3 lessons + 3 conventions + 3 process） | 2026-06-23 | ✓ 完整 |
| [`real-corpus/`](real-corpus/) | 40 文件 demo1 精选真实语料 | 2026-06-24 | ✓ 完整 |

## 核心结论

**真实项目规模下，graphify 的核心能力验证通过**：

1. ✓ 整合异构文档（代码 + lessons + conventions + process + issue tracking）
2. ✓ 跨文档自动发现（hyperedge、Surprising Connections）
3. ✓ 英文/中文 query 都能工作（**反推翻了小语料下的"中文失效"结论**）
4. ✓ God nodes 排序准确
5. ✓ 成本低（40 文件 $0.20，3 分钟）

## 主要发现 / 限制

1. ⚠️ **模糊 query 不可靠**：query 不点名 symbol 时，BFS 可能命中错误概念（demo1 上 `rate_limit_check 怎么用` 错到 JWT/纯函数）
2. ⚠️ **社区检测在真实项目信号弱**：94 个社区 cohesion 0.06-0.08，63 个"thin"被省略
3. ⚠️ 社区命名需要额外 LLM call（`graphify label` 步骤）

## 给作者已提的 issue

见 [GitHub issue](https://github.com/safishamsi/graphify/issues)（将提交 "BFS path drift on vague Chinese queries"）。

## 阅读顺序

1. 先看 [`real-corpus/docs/STRESS-TEST-REPORT.md`](real-corpus/docs/STRESS-TEST-REPORT.md)—— 真实规模数据
2. 再看 [`small-corpus/docs/INTEGRATION-AND-RETRIEVAL.md`](small-corpus/docs/INTEGRATION-AND-RETRIEVAL.md)—— 早期小语料结论
3. 对比两份报告看缩放行为
4. 看 `graphify-out/GRAPH_REPORT.md` 看自动发现的 hyperedge

## 数据

- **小语料**: 23 nodes / 31 edges / 4 communities
- **大语料**: 716 nodes / 1159 edges / 94 communities (3 hyperedges, 1 of which is a real "Benchmark CLI bug chain" cross-document discovery)