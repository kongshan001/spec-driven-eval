# Graph Report - /tmp/graphify-eval/corpus  (2026-06-23)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 21 nodes · 24 edges · 4 communities
- Extraction: 92% EXTRACTED · 4% INFERRED · 4% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.6)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- [[_COMMUNITY_Community 0|Community 0]]
- [[_COMMUNITY_Community 1|Community 1]]
- [[_COMMUNITY_Community 2|Community 2]]
- [[_COMMUNITY_Community 3|Community 3]]

## God Nodes (most connected - your core abstractions)
1. `规范 #02: 认证模块必填字段 (KS-CONV-002)` - 6 edges
2. `规范 #01: Pure Function 风格 (KS-CONV-001)` - 4 edges
3. `规范 #05: 资源必须用 context manager (KS-CONV-005)` - 4 edges
4. `踩坑 #01: JWT 必须设置 exp claim` - 4 edges
5. `流程 #03: 发布流程 (KS-PROC-003)` - 4 edges
6. `踩坑 #02: 数据库 Session 必须 try/finally close` - 3 edges
7. `流程 #01: Spec Review Checklist (KS-PROC-001)` - 3 edges
8. `踩坑 #03: 限流器 SC 写错 (off-by-one)` - 2 edges
9. `流程 #02: 事故响应流程 (KS-PROC-002)` - 2 edges
10. `src/jwt_auth.py (JWT 鉴权实现)` - 2 edges

## Surprising Connections (you probably didn't know these)
- `规范 #01: Pure Function 风格 (KS-CONV-001)` --references--> `流程 #03: 发布流程 (KS-PROC-003)`  [AMBIGUOUS]
  conventions/01-pure-function-style.md → process/03-release-flow.md
- `流程 #03: 发布流程 (KS-PROC-003)` --references--> `规范 #02: 认证模块必填字段 (KS-CONV-002)`  [EXTRACTED]
  process/03-release-flow.md → conventions/02-auth-required-fields.md
- `流程 #03: 发布流程 (KS-PROC-003)` --references--> `规范 #05: 资源必须用 context manager (KS-CONV-005)`  [EXTRACTED]
  process/03-release-flow.md → conventions/05-context-manager.md
- `规范 #01: Pure Function 风格 (KS-CONV-001)` --references--> `流程 #01: Spec Review Checklist (KS-PROC-001)`  [EXTRACTED]
  conventions/01-pure-function-style.md → process/01-spec-review-checklist.md
- `踩坑 #01: JWT 必须设置 exp claim` --references--> `规范 #02: 认证模块必填字段 (KS-CONV-002)`  [EXTRACTED]
  lessons/01-jwt-exp-claim.md → conventions/02-auth-required-fields.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **JWT 鉴权必填字段治理闭环** — 02_auth_required_fields_ks_conv_002, 01_jwt_exp_claim, src_jwt_auth, tests_test_jwt_auth, jwt_decode_require [EXTRACTED 0.95]
- **DB Session 资源管理闭环** — 05_context_manager_ks_conv_005, 02_db_session_leak, src_db_session, context_manager_with [EXTRACTED 0.95]
- **Spec Review 质量门禁** — 01_spec_review_checklist_ks_proc_001, 03_rate_limiter_off_by_one, sc_success_criteria, 01_pure_function_style_ks_conv_001 [INFERRED 0.85]

## Communities (4 total, 0 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.38
Nodes (7): 踩坑 #01: JWT 必须设置 exp claim, 规范 #02: 认证模块必填字段 (KS-CONV-002), argon2 (密码哈希算法), bcrypt (密码哈希算法), JWT decode options.require 显式声明, src/jwt_auth.py (JWT 鉴权实现), tests/test_jwt_auth.py::test_exp_required

### Community 1 - "Community 1"
Cohesion: 0.29
Nodes (7): 规范 #01: Pure Function 风格 (KS-CONV-001), 流程 #01: Spec Review Checklist (KS-PROC-001), 踩坑 #03: 限流器 SC 写错 (off-by-one), rate_limit_check 函数 (限流器), SC (Success Criteria) 手算验证, src/gaussian_noise.py (示例代码), src/median.py (示例代码)

### Community 2 - "Community 2"
Cohesion: 0.83
Nodes (4): 踩坑 #02: 数据库 Session 必须 try/finally close, 规范 #05: 资源必须用 context manager (KS-CONV-005), with 语句 (context manager 用法), src/db/session.py (DB Session 封装)

### Community 3 - "Community 3"
Cohesion: 0.67
Nodes (3): 流程 #02: 事故响应流程 (KS-PROC-002), 流程 #03: 发布流程 (KS-PROC-003), Blameless Postmortem

## Ambiguous Edges - Review These
- `规范 #01: Pure Function 风格 (KS-CONV-001)` → `流程 #03: 发布流程 (KS-PROC-003)`  [AMBIGUOUS]
  process/03-release-flow.md · relation: references

## Knowledge Gaps
- **8 isolated node(s):** `src/median.py (示例代码)`, `src/gaussian_noise.py (示例代码)`, `tests/test_jwt_auth.py::test_exp_required`, `rate_limit_check 函数 (限流器)`, `bcrypt (密码哈希算法)` (+3 more)
  These have ≤1 connection - possible missing edges or undocumented components.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What is the exact relationship between `规范 #01: Pure Function 风格 (KS-CONV-001)` and `流程 #03: 发布流程 (KS-PROC-003)`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._
- **Why does `流程 #03: 发布流程 (KS-PROC-003)` connect `Community 3` to `Community 0`, `Community 1`, `Community 2`?**
  _High betweenness centrality (0.742) - this node is a cross-community bridge._
- **Why does `规范 #02: 认证模块必填字段 (KS-CONV-002)` connect `Community 0` to `Community 3`?**
  _High betweenness centrality (0.492) - this node is a cross-community bridge._
- **Why does `规范 #01: Pure Function 风格 (KS-CONV-001)` connect `Community 1` to `Community 3`?**
  _High betweenness centrality (0.489) - this node is a cross-community bridge._
- **What connects `src/median.py (示例代码)`, `src/gaussian_noise.py (示例代码)`, `tests/test_jwt_auth.py::test_exp_required` to the rest of the system?**
  _8 weakly-connected nodes found - possible documentation gaps or missing edges._