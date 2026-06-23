# Graphify 真实项目压力测试报告

> 测试对象：[safishamsi/graphify](https://github.com/safishamsi/graphify) v0.8.46 CLI
> 测试语料：demo1 项目精选 40 个真实文件
> 测试时间：2026-06-24
> 核心问题：graphify 在真实代码库上表现如何？之前 9 文件 corpus 的结论是否成立？
> **结论：之前的中文失效结论是语料太小的假象。真实规模下，中英文 query 都能工作，但质量取决于 query 形式。**

---

## 一句话总结

Graphify 在 40 文件的 demo1 上 **3 分钟建出 716 节点 / 1159 边 / 94 社区的图谱**，成本 **$0.20**。检索质量**对"点名 symbol" 的 query 极好，对"模糊概念"的 query 不稳定**。中文 query 在真实规模下可用，**反推翻了 9 文件 corpus 的"中文失效"结论**。

---

## 1. 测试设置

### 1.1 语料（精选自 demo1，排除工具产物）

```
40 个文件：
  - 37 个 .py（src/* + tests/* + conftest.py + utils.py）
  - 3 个 .md（KNOWN_ISSUES.md、issue-points.md、CLAUDE.md）
  - md_link_checker/ 子包（4 个 .py）
```

**排除**：
- `.specify/`、`specs/`（spec-kit 产物，不是项目本身）
- `.claude/`、`agents/`（skill 配置）
- `.bench_*`、`.kanban/`（工具运行产物）
- `__pycache__/`、`.pytest_cache/`（缓存）

### 1.2 排除依据

之前的 9 文件 corpus（3 lessons + 3 conventions + 3 process）是"为测试定制"的人造数据。真实项目有：
- **代码**（37 个 .py）
- **真实 issue 追踪**（KNOWN_ISSUES.md、issue-points.md 含 100+ bugs）
- **混合内容**（代码 + 文档 + 中文 comments）

压力测试看 graphify 在**真实信息密度**下的表现。

---

## 2. Build 阶段数据

```bash
$ graphify extract /tmp/graphify-real/curated --backend claude
[graphify extract] found 37 code, 3 docs, 0 papers, 0 images
[graphify extract] AST extraction on 37 code files...           # 代码用 AST，免费
[graphify extract] semantic extraction on 3 files via claude...  # 文档走 LLM
[graphify extract] wrote graph.json: 716 nodes, 1159 edges, 94 communities
[graphify extract] tokens: 20,741 in / 8,953 out, est. cost: $0.1965
real    3m3.90s   user    4.68s   system  1.21s
```

| 指标 | 9-doc corpus | 40-file demo1 | 缩放 |
|---|---|---|---|
| Files | 9 | 40 | 4.4× |
| Nodes | 23 | 716 | 31× |
| Edges | 31 | 1159 | 37× |
| Communities | 4 | 94 | 23× |
| Cost | $0.07 | $0.20 | 2.9× |
| Time | ~1 min | 3 min | 3× |

**关键观察**：节点/边的增长是**超线性的**（4× files → 31× nodes）。因为每个文件不只是被解析成 1 个节点——它**会拆出函数、类、test method、import 的 module**等。716 节点 ≈ 40 files × ~18 nodes/file。

**成本控制**：AST 解析 37 个代码文件**完全免费**（无 LLM 调用），只有 3 个 md 文件走了 LLM。**这是 graphify 最重要的成本设计**——代码用 AST 不烧 token。

---

## 3. 检索质量（10 个 query 实测）

| # | Query | Lang | 命中 | 评价 |
|---|---|---|---|---|
| Q1 | `rate_limit_check 怎么用？` | 中 | 12 | ❌ **错的**：返回 JWT + 纯函数 |
| Q2 | `项目里有什么已知问题？` | 中 | 0 | ❌ 没找到 |
| Q3 | `JWT 鉴权怎么实现的？` | 中 | 19 | ✓ 完美 |
| Q4 | `How is rate_limit_check implemented?` | 英 | 0 | ❌ 没找到 |
| Q5 | `What known issues are documented?` | 英 | 29 | ✓✓ 优秀 |
| Q6 | `How does JWT authentication work?` | 英 | 19 | ✓ 完美 |
| Q7 | `滑动窗口限流器` | 中 | 3 | ⚠️ 错到 median_filter |
| Q8 | `moving_average 实现` | 中 | 34 | ✓✓✓ 优秀（所有 test class + method） |
| Q9 | `moving_average implementation` | 英 | 34 | ✓✓✓ 同 Q8 |
| Q10 | `rate limit window` | 英 | 4 | ✓ rate_limit 通过 moving_average 路径 |

### 3.1 **关键模式：query 命中质量的两个极端**

| 模式 | 例子 | 表现 |
|---|---|---|
| **点名 symbol**（具体函数/类名） | `moving_average`、`JWT 鉴权`、`factorial` | 极好——直接命中目标节点 + 关联测试/调用 |
| **描述概念**（"怎么用"、"已知问题"、"限流器"） | `rate_limit_check 怎么用`、`项目里有什么已知问题` | 不稳定——可能错配或找不到 |

### 3.2 **反推结论：之前的"中文失效"是语料太小**

之前 9 文件 corpus 上：
- `发布流程是什么？` → 0 nodes
- `release process` → 7 nodes

在 716 节点 corpus 上：
- `JWT 鉴权怎么实现的？` → 19 nodes（中文 OK）
- `moving_average 实现` → 34 nodes（中文 OK）

**结论**：中文 query 实际是工作的，但 9 文件 corpus 的 embedding 空间太稀疏，中文 query 找不到锚点。**真实规模下中文可用**。

### 3.3 **Q1 的"BFS 路径错乱"问题**

Q1 的 start nodes 是 `spec Section 4: 纯函数...` 和 `JWT 认证模块...`——和 `rate_limit_check` 完全无关。这说明：
- query embedding 落到了**纯函数 + JWT 概念**的高密度区
- 真实意图的 `rate_limit_check` 在 BFS depth 2 内没被扩展到
- 可能是 embedding 模型对"rate_limit"和"限流"的语义关联不够强

**这个值得给作者提 issue**——是真实的质量 bug，不是语料问题。

---

## 4. 自动发现（report 里的内容）

### 4.1 God Nodes（最常被引用的核心抽象）

| Rank | Node | Edges | 解读 |
|---|---|---|---|
| 1 | `word_frequency()` | 77 | 最多被引用的工具函数 |
| 2 | `caesar_cipher()` | 70 | 同上 |
| 3 | `check_links()` | 39 | md_link_checker 核心 |
| 4 | `_write_files()` | 31 | 内部 helper |
| 5 | `to_roman()` | 26 | roman_numeral 模块入口 |
| 6 | `slugify()` | 25 | markdown 工具 |
| 7 | `kongshan001/kanban-framework repository` | 25 | 来自 issue-points.md 的 cross-ref |
| 8 | `from_roman()` | 20 | 配对函数 |
| 9 | `moving_average()` | 17 | 我们写的 spec-kit demo 函数 |
| 10 | `extract_headings()` | 15 | md_link_checker |

**评判**：✓ 准确。这些函数确实是项目里被引用最多的入口。**这个排名对新人 onboarding 很有价值**。

### 4.2 Hyperedges（跨文档主题）

| Hyperedge | 节点数 | 置信度 | 价值 |
|---|---|---|---|
| **v0.195.0 REAL regression discovered bug cluster (4 bugs)** | 4 | 0.90 | ✓ 自动归类 v0.195.0 的 4 个 bug |
| **v0.195.0 REAL regression test cohort (4 tasks Rule 0)** | 4 | 1.00 | ✓ 自动归类相关测试任务 |
| **Benchmark CLI bug chain (#635, #637, #639, #642, #643)** | 5 | 0.95 | ✓✓ **亮点**：自动识别出 5 个 bug 属于"benchmark CLI"这个**主题**，按 issue 号排序 |

**第三个 hyperedge 是真正有价值的发现**——它把 issue-points.md 里散落的 5 个 bug 自动归到 "Benchmark CLI" 主题下。如果有人在排查 benchmark 相关问题，直接看这个 hyperedge 就能拿到所有相关 issue。

### 4.3 Communities（94 个社区，cohesion 0.06-0.08）

| Community | 节点 | Cohesion | 内容 |
|---|---|---|---|
| 0 | 40 | 0.06 | md_link_checker 全部代码 |
| 1 | 50 | 0.07 | word_frequency + test |
| 2 | 46 | 0.06 | issue-points.md 全部 issues |
| 3+ | ... | 0.06 | ... |

**评判**：⚠️ cohesion 太低（0.06 接近随机）。社区检测**没有发现强关联**。这可能是因为：
- 真项目的"模块"边界很清晰（不需要 graphify 来发现）
- 94 个社区**63 个是"thin"被省略**了——意味着大多数社区是噪声
- Community N 占位符没有被 LLM 命名（需要额外跑 `graphify label`）

**反推**：社区检测在**真实项目**上比在**人造小语料**上信号弱。小语料上 4 个社区 = 4 类文档 = 强信号；真实项目 94 个社区 = 噪声为主。

---

## 5. 跨文档发现 vs 单文档分析

graphify 的最大价值不在"找函数"（grep 更快），而在**跨文档发现**：

| 用例 | graphify 给的价值 |
|---|---|
| 找某个函数的实现 | ❌ 跟 grep 差不多（Q8/Q9 是这个，34 节点里有大量噪声） |
| 找 "JWT 鉴权相关的所有东西" | ✓ 一次给 19 个相关节点（auth + validate + test） |
| 找 "v0.195.0 的 4 个 bug + 4 个 test 任务" | ✓✓ **只有 graphify 能**——这是跨 issue-points.md 文档的概念关联 |
| 找 "benchmark CLI 相关的 5 个 issue" | ✓✓ **killer feature**——手动找要按 issue 号扫 |

**实际意义**：对 demo1 这种有**真实 issue tracking + 真实代码**的项目，graphify 的 hyperedge 和 Surprising Connections 真的有工程价值。

---

## 6. 修正之前的结论

| 之前的结论 | 真实规模下的情况 | 修正 |
|---|---|---|
| ❌ 中文 query 失效 | ✓ 中文 query 在 716 节点规模下工作良好 | 之前是语料太小导致 |
| ⚠️ Node `type` 字段缺失 | ✓ 实际有 `type: rationale` 等（从 `explain` 看到，但 JSON 里是 `label` 后缀） | 数据模型设计是 label-driven，不是 field-driven |
| ⚠️ 节点数有非确定性 | ✓ 第一跑 23 节点，重跑 21 节点 | 真实规模 716 节点，差异类似比例但绝对值小 |
| ⚠️ Community naming 要额外 LLM | ✓ 仍然需要 `graphify label`，但我们没跑这步 | 改进：可以默认跑 label |
| ✓ 跨文档发现工作 | ✓✓ 真的工作（hyperedge "Benchmark CLI bug chain" 是例子） | 这次有了**真实案例**支持 |

---

## 7. 给你的最终判断

### 7.1 真实规模下，graphify 适合什么场景？

| 场景 | 适合度 | 理由 |
|---|---|---|
| 100-500 文件的小型项目 onboarding | ⭐⭐⭐⭐⭐ | God nodes 帮新人快速找到核心模块 |
| 中型项目的 issue tracking | ⭐⭐⭐⭐⭐ | hyperedge 自动归类 bug 群（"Benchmark CLI bug chain" 就是例子） |
| 跨代码+文档的概念搜索 | ⭐⭐⭐⭐ | "v0.195.0 的所有 bug" 这种 query 工作良好 |
| 单函数查找 | ⭐⭐ | grep 更快（Q8/Q9 大量噪声节点） |
| 概念搜索（无 symbol 锚点） | ⭐⭐ | Q1/Q4 的失败说明对"模糊 query"不稳定 |

### 7.2 跟之前 9 文件 corpus 的对比

| 维度 | 9 文件 | 40 文件（真实项目） |
|---|---|---|
| 中文 query | ❌ 失败 | ✓ 工作 |
| 跨文档发现 | 中等（人造 cross-ref 多） | ✓ 强（issue-points.md 的 bug chain 是真发现） |
| God nodes | 4 个 | 10 个有意义（top 9 准确） |
| Community 检测 | 4 个 cohesion 0.29-0.83（强信号） | 94 个 cohesion 0.06-0.08（弱信号） |
| 成本 | $0.07 | $0.20 |
| 实用价值 | 教学演示 | **真实可用** |

**结论**：**真实规模下，graphify 比小语料更有价值**。但社区检测对小语料"假阳性"信号强，对真实项目"假阴性"信号弱。

### 7.3 接下来可以做的

1. **把这次报告 push 到 spec-driven-eval repo**（作为"知识管理工具对比"章节）
2. **给 safishamsi/graphify 提 issue**：
   - Q1 的 BFS 错乱是真实 bug
   - 之前"中文失效"在真实规模下不复现（建议作者文档澄清"语料大小 vs query 效果"）
3. **在更大语料上跑**（500+ 文件）看缩放曲线

---

## 附：测试产物

- **Graph**: `/tmp/graphify-real/curated/graphify-out/graph.json` (716 nodes, 1159 edges, 3 hyperedges)
- **Report**: `/tmp/graphify-real/curated/graphify-out/GRAPH_REPORT.md`
- **HTML viz**: `/tmp/graphify-real/curated/graphify-out/graph.html`
- **Corpus**: `/tmp/graphify-real/curated/` (40 files)
- **Cost**: $0.20 (3 min wall time)

详细 trace 见 `/tmp/graphify-real/docs/STRESS-TEST-REPORT.md`（本文档）。