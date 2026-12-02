---
name: moclab-dev
description: MocLab 开发总调度入口：按当前意图在 14 个精选上游 Skill（Oil Dev、Matt Pocock、Superpowers）间路由与衔接，统一代码检索优先级（rg / CodeGraph / zvec-grep）、跨套件冲突仲裁与阶段停止点。当用户显式点名 moclab-dev，或需要在探索、设计、规划、TDD、审查与治理多个阶段间串联协作时使用。
---

# MocLab 开发总调度入口

作为当前会话的显式总入口，本 Skill 一旦加载，后续自然语言指令均按下方路由与仲裁规则执行。通过宿主 Skill 能力加载对应子 Skill；若宿主仅支持文件读取，直接读取其已安装目录下的 `SKILL.md`（相对路径相对该子 Skill 目录解析）。缺少某项时明示名称与影响，并用仓库已有工具继续完成可做部分。

## 1. 意图路由表

| 当前意图 | 优先入口 | 本轮交付 |
| --- | --- | --- |
| 读懂仓库、追调用链、做目录/大文件体检 | `oil-explore` | 可定位到源码的调用链或结构快照；只读请求出完证据即结束 |
| 查仓外文档、技术选型、对比竞品/开源库 | `oil-research` | 一手来源对比、工程代价与仍需本地验证的假设 |
| 需求模糊、重大设计取舍未收敛 | `grilling` | 按依赖关系逐轮追问并给推荐选项，收敛后再进入规划 |
| 实现功能、协调跨模块改动 | `oil-plan` | 按规模分级定范围与验收；实质改动后交 `oil-code-review` 审 diff（单审代码直入后者） |
| 把边界清晰的任务交给另一 CLI | `oil-delegate` | 带目标、允许路径、模式与验收派发；读代码/评审显式只读，回收后本仓核验 |
| 排查原因不明的缺陷或回归 | `oil-bug-fix` | 复现用例、根因定位与源头修复；触发升级条件时转 `systematic-debugging` |
| 判断模块边界是否退化、接口该不该拆 | `improve-codebase-architecture` | 先出候选与图，用户选定后用 `codebase-design` + `grilling` 定方案，落盘术语/ADR 用 `domain-modeling` |
| 里程碑后清理大文件、文档、慢测与分支/worktree | `oil-govern` | 基于 Git 与项目配置输出可核查维护清单；仅盘点时停在建议 |

## 2. 检索路由优先级（有索引即用，无索引自动回退）

1. **精确字面、报错信息、配置键、文件名或正则**：优先用 `rg` / 宿主原生搜索。
2. **代码结构、符号定义、调用链与改动影响面**：项目根存在 `.codegraph/` 且工具可用时，优先用 `CodeGraph`（`codegraph_explore` / `codegraph` CLI）；图上缺动态边时回源码调用点核对。
3. **概念/语义模糊发现，或跨 Markdown 文档与代码混合检索**：存在 `.zvec-grep/` 且工具可用时，优先用 `zvec-grep`（`zg`）。
4. **硬边界**：未获用户明确要求，不擅自初始化或重建索引；首个工具已返回足够原文即停，不重复检索；无索引直接走原生搜索、Git 与局部读源码。

## 3. 跨套件冲突仲裁

1. **`oil-plan` vs `test-driven-development`**：用户要求测试先行或模块约定 TDD 时，允许对当前单个测试文件高频跑红绿循环；全量测试与重型构建仍服从 `oil-plan` 的合并门禁。
2. **`oil-bug-fix` vs `systematic-debugging`**：默认走 `oil-bug-fix`；仅当连续 2 轮定位假设被证伪、涉及并发/状态污染/偶发故障或用户点名时，才转交 `systematic-debugging`，并**直接继承已有复现用例与已排除假设，禁止从零重扫**。
3. **`grilling` vs `oil-plan`**：需求边界或架构方向未定，先 `grilling` 收敛再进 `oil-plan`；需求清晰的小改动直接跳 `oil-plan`（或直改），不额外追问。
4. **Matt 架构设计 → Oil 交付闭环**：`improve-codebase-architecture`（出候选）→ 用户选定 → `codebase-design` + `grilling`（定接口/接缝）→ 按需 `domain-modeling`（写术语/ADR）→ **动代码前交回 `oil-plan` 锁范围，改完走 `oil-code-review` 审 diff**。

## 4. 阶段停止点与权限边界

- **只读即停**：摸底、外部调研、架构诊断、治理盘点完成后直接停下汇报，不顺手改代码。
- **方案确认门禁**：跨模块 `oil-plan` 方案或 `grilling` 关键取舍未获用户确认前，禁止开始写业务代码。
- **交付实跑验证**：任何声称“已修复 / 已完成 / 测试通过”前，必须通过 `verification-before-completion` 对照本次实际运行的命令输出与覆盖范围。
- 选择入口不自动授予写入、外部委派或发布权限；用户已点名具体子 Skill 时直接从该处开始。

## 5. 典型多阶段串联路径

- **陌生仓库摸底 / 定期体检**：`oil-explore`（优先 `CodeGraph`）→ 仅查结构到此结束；评估模块重构再转 `improve-codebase-architecture`
- **需求模糊的跨模块功能**：`oil-explore` → `grilling` → `oil-plan` → 实现（按需 `test-driven-development`）→ `oil-code-review` → `verification-before-completion`
- **疑难 / 偶发缺陷**：`oil-bug-fix` → 若 2 轮假设失败转 `systematic-debugging`（继承已有证据）→ `verification-before-completion`
- **技术选型 + 第二意见**：`oil-research` → `oil-delegate`（显式只读评审）
