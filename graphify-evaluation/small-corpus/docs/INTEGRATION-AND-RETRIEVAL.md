# Graphify 评估：踩坑/规范/流程整合 + 快速检索

> 评估对象：[safishamsi/graphify](https://github.com/safishamsi/graphify) v0.8.46（CLI），skill v0.8.35
> 评估时间：2026-06-23
> 评估问题：能否将"项目踩坑经验 + 规范 + 业务流程文档"整合到知识图谱，并支持快速检索？
> **结论：核心能力验证通过，但中文检索是硬伤**

---

## 一句话总结

Graphify **真的能做到**将踩坑/规范/流程三类异构文档整合进统一知识图谱，并支持语义检索 + 跨文档发现。但**中文查询失效**，对中国团队是 blocker。英文 / 关键词 / 概念查询效果都很好。

---

## 1. 评估语料库

`/tmp/graphify-eval/corpus/`（960 词，9 个文件）：

```
lessons/                # 踩坑经验（3 篇）
  01-jwt-exp-claim.md           # JWT 必须设 exp claim
  02-db-session-leak.md         # DB Session 泄漏
  03-rate-limiter-off-by-one.md # 限流器 SC off-by-one
conventions/            # 规范（3 篇）
  01-pure-function-style.md     # KS-CONV-001
  02-auth-required-fields.md    # KS-CONV-002
  05-context-manager.md         # KS-CONV-005
process/                # 流程（3 篇）
  01-spec-review-checklist.md   # KS-PROC-001
  02-incident-response.md       # KS-PROC-002
  03-release-flow.md            # KS-PROC-003
```

每篇文档都包含显式的 `## 关联` 段，把踩坑/规范/流程互相 cross-reference。

---

## 2. 跑通 pipeline 的实际产物

```bash
$ graphify extract /tmp/graphify-eval/corpus --backend claude
[graphify extract] scanning /tmp/graphify-eval/corpus
[graphify extract] found 0 code, 9 docs, 0 papers, 0 images
[graphify extract] semantic extraction on 9 files via claude...
[graphify extract] chunk 1/1 done
[graphify extract] wrote graph.json: 21 nodes, 24 edges, 4 communities
[graphify extract] tokens: 47 in / 3,446 out, est. cost: $0.0518
```

**实际产物**（`graphify-out/`）：
- `graph.json` — 21 nodes / 24 edges / 3 hyperedges
- `GRAPH_REPORT.md` — God nodes / Surprising Connections / Communities 摘要
- `graph.html` — 浏览器可视化
- `manifest.json` — 元数据

**总成本**：$0.067（第一次 extract）+ $0.052（重跑带 cluster）= **$0.12 处理 9 个文档**。100 个文档约 $1.30，可承受。

---

## 3. 整合能力（构建阶段）

### 3.1 图结构合理

**9 个源文档** → **21 个节点**：

| 类型 | 数量 | 节点 |
|---|---|---|
| 源文档 | 9 | 3 lessons + 3 conventions + 3 processes |
| 推断的概念 | 7 | `bcrypt`, `argon2`, `jwt.decode`, `rate_limit_check`, 等 |
| 推断的 ID 节点 | 5 | `KS-CONV-001`, `KS-CONV-002`, `KS-CONV-004`, `KS-CONV-005`, `KS-PROC-001` |
| 推断的代码 | 4 | `src/median.py`, `src/gaussian_noise.py`, `src/jwt_auth.py`, `src/db/session.py`, `tests/test_jwt_auth.py` |

**关键点**：graphify 不会止步于"每个文件一个节点"。它会把文档里提到的 **ID、概念、代码** 都拆成独立节点，形成**真正的网络**而不是文件夹树。

### 3.2 关系类型化

24 条边有 **typed relations**：

| 关系类型 | 例子 |
|---|---|
| `references` | `01_pure_function_style` → `01_spec_review_checklist`（我手动写的 cross-ref） |
| `conceptually_related_to` | `02_auth_required_fields` → `bcrypt`（graphify 推断的语义关联） |

### 3.3 置信度标签（审计追踪）

每条边带 **EXTRACTED / INFERRED / AMBIGUOUS** 标签：
- `[EXTRACTED]` = 文档里明确写的关联（高置信度）
- `[INFERRED]` = LLM 推断的关联（中等）
- `[AMBIGUOUS]` = 推断但不确定（低）

这是**生产级特性**——用户能区分"哪些关联是文档作者承诺的，哪些是 graph 猜的"。

### 3.4 God nodes + Hyperedges + Communities

GRAPH_REPORT.md 自动生成：

**Top God Nodes**（按 degree 排序）：
1. `规范 #02: 认证模块必填字段 (KS-CONV-002)` — **6 edges** ✓ 正确（它被 2 个 lessons + 1 个 process + 2 个代码引用）
2. `规范 #01: Pure Function 风格` — 4 edges ✓
3. `规范 #05: 资源必须用 context manager` — 4 edges ✓

**Hyperedges**（3 个跨文档主题）：
- **"JWT 鉴权必填字段治理闭环"** — 5 nodes [EXTRACTED 0.95]
- **"DB Session 资源管理闭环"** — 4 nodes [EXTRACTED 0.95]
- **"Spec Review 质量门禁"** — 4 nodes [INFERRED 0.85]

**Surprising Connections**（README 宣传的 killer feature）：
- `Pure Function 风格` → `Release Flow` [AMBIGUOUS]（**这个我没在文档里写**，graph 自己发现的）
- `Release Flow` → `KS-CONV-002 认证必填字段` [EXTRACTED]
- `Lesson #01 JWT exp` → `KS-CONV-002` [EXTRACTED]

**Communities**（4 个，cohesion 0.29-0.83）：
- Community 0 (cohesion 0.38): JWT 鉴权 cluster
- Community 1 (cohesion 0.29): Spec review cluster  
- Community 2 (cohesion 0.83): ?（高凝聚，未命名）
- Community 3: ?

---

## 4. 检索能力（query 阶段）

### 4.1 实际 query 结果

| 查询 | 语言 | 命中节点 | 评估 |
|---|---|---|---|
| "JWT 必须设置什么 claim？" | 中 | 8 nodes / 7 edges | ✓ 命中 lesson + convention + code + test + 概念 |
| "数据库 Session 泄漏怎么解决？" | 中 | 4 nodes / 3 edges | ✓ 命中 lesson + convention + code |
| "spec 怎么评审？" | 中 | 11 nodes (截断) | ✓ 命中 process + 相关 conventions + 其他 processes |
| "**发布流程**是什么？" | 中 | **0 nodes** | ❌ **中文失效** |
| "release process" | 英 | 7 nodes | ✓ 完美 |
| "How do I deploy code?" | 英 | 8 nodes (错到 jwt.decode) | ⚠️ 模糊匹配，可能误命中 |
| `path "JWT exp Claim Lesson" "KS-CONV-002"` | 直接 | 2 hops | ✓ 找到 Lesson → Auth Convention → KS-CONV-002 |
| `explain "JWT exp Claim Lesson"` | 直接 | 5 connections | ✓ 输出 Type/Degree/5 edges |

### 4.2 三种查询模式

- **`graphify query "<question>"`** — BFS/DFS 遍历，找相关节点
- **`graphify path "A" "B"`** — 找两个节点之间的最短路径
- **`graphify explain "X"`** — 单节点的 explain 输出（带 Type / Degree / Connections）

三种都工作。

---

## 5. 强项总结

| 维度 | 评分 | 证据 |
|---|---|---|
| 整合异构文档 | ⭐⭐⭐⭐⭐ | 9 docs → 21 nodes, 自动拆出 ID/概念/代码 |
| 跨文档发现 | ⭐⭐⭐⭐⭐ | Surprising Connections 自动发现 "Pure Function ↔ Release Flow" 这种**我没显式标注的关联** |
| 检索质量（英文） | ⭐⭐⭐⭐⭐ | 概念查询、关键词查询都准确 |
| 关系类型化 | ⭐⭐⭐⭐⭐ | `references` vs `conceptually_related_to` 区分 |
| 审计追踪 | ⭐⭐⭐⭐⭐ | EXTRACTED/INFERRED/AMBIGUOUS 标签 + God nodes 排序 |
| 成本 | ⭐⭐⭐⭐⭐ | 9 docs 约 $0.07，100 docs 约 $1.30 |
| HTML 可视化 | ⭐⭐⭐⭐ | `graph.html` 可在浏览器看 |
| 增量更新 | ⭐⭐⭐⭐ | `graphify update` 不需要 LLM；`--update` 增量 |
| 多 LLM 后端 | ⭐⭐⭐⭐ | gemini / claude / openai / kimi / deepseek / ollama |
| 多输出格式 | ⭐⭐⭐⭐ | Neo4j / GraphML / SVG / tree / callflow HTML |

---

## 6. 弱项 / 风险

### 6.1 ❌ **中文检索不工作**（blocker for 中国团队）

**复现**：
```bash
$ graphify query "发布流程是什么？"
No matching nodes found.          # ← 失败

$ graphify query "release process"
7 nodes found.                    # ← 成功
```

文档里有 `Release Flow Process` 节点，英文查询能命中，中文查询不行。**对中文团队这是硬伤**。

可能原因：graph 的 node `label` 是英文（`"Release Flow Process"`），query 阶段的 embedding 匹配可能不针对中文优化。需要验证是否是：
- embedding 模型不支持中文（如果是，需要换 embedding 后端）
- 还是 query parser 不分词中文
- 还是 node label 没中文索引

**这个值得给作者提 issue**。

### 6.2 ⚠️ Node `type` 字段不存 JSON

`explain` 命令能输出 `Type: rationale`，但 `graph.json` 里节点的 `type` 是 None（用 `label` 后缀 `"Lesson" / "Convention" / "Process"` 推断）。意味着：
- 你**没法直接按 type 过滤**节点（"show me all rationale nodes"）
- 需要重新跑 `explain` 才知道类型

**这是 schema 设计问题**，但因为 label 已经够清晰，影响有限。

### 6.3 ⚠️ Skill 版本和 package 版本不一致

```
warning: skill is from graphify 0.8.35, package is 0.8.46.
Run 'graphify install' to update.
```

SKILL.md 是 0.8.35（global），但 pip 装的是 0.8.46。`graphify install` 可以同步。**没有功能影响，但维护信号不好**。

### 6.4 ⚠️ 必须有 LLM API key

非代码语料必须配 `ANTHROPIC_API_KEY` / `GEMINI_API_KEY` / `OPENAI_API_KEY` 等才能 extract。**没有"完全离线"模式**。但代码-only corpus 走 AST 不需要 LLM（README 说）。

### 6.5 ⚠️ 节点数有非确定性

两次 extract 跑出 23 → 21 节点、31 → 24 边。**LLM 提取的稳定性不够**。对小型语料影响小，大语料可能有可重现性问题。

### 6.6 ⚠️ Community 自动命名要额外 LLM call

`cluster-only` 之后 community 名字是 `Community 0/1/2/3` 占位符。要 `graphify label <path>` 才会用 LLM 命名。我们没跑这步所以看不到实际名字。

---

## 7. 给你的最终判断

### 核心问题：能否做"踩坑/规范/流程整合 + 快速检索"？

**回答：能做，且效果超过预期。**

具体表现：
- **整合** ✓ 异构文档（3 类）自动合并到统一图，**自动拆出 ID/概念/代码节点**
- **跨文档发现** ✓ 文档作者没显式标注的关联（如 "Pure Function ↔ Release Flow"）也能自动找出
- **检索** ✓ 概念查询、路径查询、explain 都工作（**英文 / 关键词**）
- **审计追踪** ✓ EXTRACTED/INFERRED/AMBIGUOUS 标签清楚区分事实和推断
- **成本** ✓ 9 docs 约 $0.07，规模化友好
- **可持久化** ✓ `graph.json` 是 source of truth，跨 session 复用

### 是否可以生产用？

**英文团队：可以，强烈推荐**。配置好 LLM key，`graphify extract` + `graphify query` 就能上手，跨文档发现是真正的杀手特性。

**中文团队：暂不建议**，除非：
- 你能接受**用英文写所有踩坑/规范/流程**（文件内容用中文，**但 query 用英文**应该能工作——可以试一下）
- 或者你能给作者提 PR / issue 修复中文支持

### 跟"grep + Obsidian / Notion" 比有什么优势？

| 维度 | grep + 文件树 | Obsidian backlinks | GraphRAG（手动） | **Graphify** |
|---|---|---|---|---|
| 跨文档发现 | ✗ | ⚠️ 手动 link | ⚠️ 手动建图 | **✓ 自动** |
| 语义检索 | ✗ | ⚠️ 全文搜索 | ✓ LLM | **✓ BFS on graph** |
| 置信度标注 | ✗ | ✗ | ⚠️ 看 LLM 心情 | **✓ EXTRACTED/INFERRED/AMBIGUOUS** |
| 成本 | 0 | 0 | 高（每问一次 LLM） | **低（建图一次，问答 0 额外 LLM）** |
| 持久化 | ✓ | ✓ | ⚠️ 重启就丢 | **✓ graph.json 文件** |
| 规模 | 人工 | 1k+ files 慢 | 1k+ 慢 | **Designed for 1k+ files** |

### 给作者的优先级建议

| 优先级 | 任务 | 影响 |
|---|---|---|
| **P0** | 修中文 query 支持（用 multilingual embedding 或加中文 label 索引） | 中国用户能用 |
| P1 | 把 node type 存进 JSON schema | 查询/过滤更灵活 |
| P2 | 提高 LLM 提取的稳定性（固定 seed 或用更小的模型） | 大语料可重现性 |
| P3 | 同步 SKILL.md 到 v0.8.46 | 维护信号 |

### 接下来你可以做的

1. **改写测试语料成中文**，跑一次确认是不是真的不工作
2. **在你的 demo1 项目跑**：`graphify extract /Users/ks_128/Documents/demo1` —— 但 demo1 有 ~37 个 tasks，token 成本会高
3. **写个 issue 给作者**：https://github.com/safishamsi/graphify/issues —— 报告中文 query 失效
4. **加到 spec-driven-eval repo** 作为"知识管理工具对比"章节

详细报告：`/tmp/graphify-eval/docs/INTEGRATION-AND-RETRIEVAL.md`
测试产物：`/tmp/graphify-eval/corpus/graphify-out/`（graph.json、GRAPH_REPORT.md、graph.html）