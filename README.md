# MocLab Dev Skills

一套精简、零冲突的编码 Agent 开发工作流合集：由 **1 个显式总调度入口（`moclab-dev`）** 和 **14 个精选自 MIT 上游仓库的子 Skill** 组成，直接同步在 `skills/` 目录中，**一行 `npx skills add` 即可全量安装**，无需克隆仓库或运行 shell 脚本。

---

## 一、一行安装

```bash
npx skills add Zhong0118/moclab-dev-skills -g
```

如果只安装给指定宿主，或只需要其中某几个 Skill：

```bash
# 指定宿主（Codex / OpenCode 走通用目录 ~/.agents/skills；Claude Code / Antigravity 自动建软链）
npx skills add Zhong0118/moclab-dev-skills -g --skill '*' -a claude-code -a codex -a opencode -a antigravity -y

# 只装某几个单品
npx skills add Zhong0118/moclab-dev-skills -g --skill moclab-dev --skill oil-govern
```

> **环境要求**：
> - `oil-*` 附带的确定性校验脚本依赖 **Python 3.10+**（仅使用标准库，无第三方依赖）。
> - `CodeGraph`（`.codegraph/`）与 `zvec-grep`（`.zvec-grep/`）为**可选增强**：仓库已有索引时会优先使用，没有索引时自动回退到原生搜索与 `rg`，不强制安装。
> - 使用 `oil-delegate` 跨 CLI 委派时，目标 CLI（如 Claude Code / Codex）需在本机另行安装并登录。

---

## 二、怎么用最顺手（两种调用方式）

### 方式 A：显式总入口（推荐用于完整功能开发 / 多阶段协作）
在新会话开头先点名一次 `moclab-dev`（如 `/moclab-dev` 或说一句「用 moclab-dev ...」），把路由与冲突仲裁规则加载进当前会话；**之后整场对话都可以直接用自然语言推进**，Agent 会自动按阶段选择并交接下游 Skill，并在方案确认与交付前停下来等你拍板。

> 如果单个会话聊得特别长触发了上下文压缩（`/compact`），顺手再提一句「继续按 moclab-dev 流程」即可。

### 方式 B：单步直达（适合只做一件明确小事）
平时只做单一动作时，不必刻意绕道总入口——直接用自然语言提问，Agent 会根据 14 个子 Skill 的职责描述直接命中对应项，或者直接点名子 Skill 名称（如「用 `oil-govern` 盘点一下分支和大文件」）。

---

## 三、自然语言触发速查表（说什么 → 调哪个 Skill → 怎么衔接）

| 你想做什么 | 怎么用自然语言说（示例关键词） | 实际会调到哪个 Skill | 你会看到什么结果 & 停止点 |
| --- | --- | --- | --- |
| **摸清陌生仓库 / 查调用链** | “先别改代码，帮我**摸底这个仓库的目录、测试入口和登录调用链**” | `oil-explore` | 只读输出目录结构、调用链与可复用模块，**出完结论即停**（有 `.codegraph/` 时自动走图谱） |
| **技术选型 / 外部工具调研** | “帮我**调研对比** X 和 Y 两个开源库，给一手文档依据和工程代价” | `oil-research` | 并行检索一手资料、过滤水文，长报告落盘为 Markdown |
| **需求还没想透、怕想漏边界** | “我要做多端同步，先别写计划，用 **grilling 拷打一下我的方案**” | `grilling` | 按依赖关系逐轮追问并给建议，**收敛完决策才进入规划** |
| **做新功能 / 跨模块改造** | “用 **moclab-dev 实现**批量导出功能，先给方案再动手” | `oil-explore` → `oil-plan` → `oil-code-review` → `verification-before-completion` | 小改动直接改；跨模块先出方案等你确认，改完由脚本查越界与大文件膨胀，实跑命令后交付 |
| **核心逻辑要严格测试先行** | “这个状态机很关键，**用 TDD 测试先行**逐个行为实现” | `test-driven-development`（衔接 `oil-plan`） | 单个测试文件高频跑红绿循环；全量测试与重型构建留到最后合并门禁 |
| **排查原因不明的 Bug** | “这个报错偶发复现不了，帮我**查根因并修复**” | `oil-bug-fix`（2 轮未定位自动升级 `systematic-debugging`） | 先建失败复现用例，追到坏数据源头修复；升级系统调试时会继承已有假设，不从零重扫 |
| **只审已写好的代码改动** | “帮我 **review 一下当前分支的 diff**，重点看越界和隐患” | `oil-code-review` | 先跑确定性脚本抓计划外文件、禁改路径与大文件增长，再按风险做深度审查 |
| **把任务派给另一个 CLI 做第二意见** | “用 **oil-delegate 让 codex 只读审查**我刚才改的这两个文件” | `oil-delegate` | 显式以只读模式委派外部 CLI，返回结构化意见并由当前会话核实 |
| **定期看模块边界是不是长歪了** | “扫描一下这仓库的**模块边界和架构退化**，看看哪些该拆” | `improve-codebase-architecture` → `codebase-design` / `grilling` / `domain-modeling` | 先输出带 Mermaid 的 HTML 诊断候选，等你选中具体候选后再讨论接口与接缝，**不擅自动代码** |
| **阶段迭代后仓库大扫除** | “做一个**里程碑治理体检**：看大文件、过期文档、慢测和未合并分支” | `oil-govern` | 跑 Python 确定性审计脚本，输出分支看板、大文件清单与文档死链，确认后再清理 |

---

## 四、这套组合的协作逻辑（为什么选这 14 个、怎么防打架）

三个上游仓库各自只解决开发里的某一段，混装全套极易出现同名触发词抢路由。本合集做了减法，并由 `moclab-dev` 固定了四条衔接规则：

```mermaid
%%{init: {'flowchart': {'nodeSpacing': 20, 'rankSpacing': 28, 'padding': 10}, 'themeVariables': {'fontSize': '16px'}}}%%
flowchart TD
    Entry(["`**moclab-dev** 总入口`"]):::entry

    Explore["`**oil-explore** · 摸底 \n**oil-research** · 选型`"]:::oil
    Arch["`**improve-codebase-architecture** \n 架构诊断`"]:::matt
    Bug["`**oil-bug-fix**\n 复现排错`"]:::oil

    Grill["`**grilling**\n方案追问`"]:::matt
    Design["`**codebase-design**\n**domain-modeling**`"]:::matt
    SysDebug["`**systematic-debugging**\n系统调试`"]:::sp

    Plan["`**oil-plan**\n分级规划`"]:::oil
    TDD["`**test-driven-development**\n局部 TDD`"]:::sp
    Delegate["`**oil-delegate**\n跨 CLI 派单`"]:::oil

    Review["`**oil-code-review**\n脚本审 diff`"]:::oil
    Verify["`**verification-before-completion**\n实跑验证`"]:::sp
    Govern["`**oil-govern**\n里程碑治理`"]:::oil

    Entry --> Explore & Arch & Bug
    Explore --> Grill
    Arch --> Design --> Grill
    Grill -->|"确认方案"| Plan
    Plan -.->|"按需"| TDD & Delegate
    Plan --> Review --> Verify
    Bug -->|"2 轮未定位"| SysDebug
    Bug & SysDebug --> Verify
    Verify -.->|"阶段收尾"| Govern

    classDef entry fill:#1D4ED8,stroke:#1E40AF,color:#FFFFFF,stroke-width:2px
    classDef oil fill:#EFF6FF,stroke:#2563EB,color:#0F172A,stroke-width:1.5px
    classDef matt fill:#FEF3C7,stroke:#D97706,color:#1C1917,stroke-width:1.5px
    classDef sp fill:#ECFDF5,stroke:#059669,color:#064E3B,stroke-width:1.5px
```

> 图例配色按来源区分：**深蓝** `moclab-dev` 总入口 · **浅蓝** Oil Dev 主流程与治理 · **暖黄** Matt Pocock 设计与架构 · **浅绿** Superpowers 交付与排错纪律。

四条核心仲裁规则：
1. **规划控频 vs TDD 红绿循环**：写核心逻辑开启 `test-driven-development` 时，允许对单个测试文件高频跑红绿循环；全量测试套件和重型构建仍服从 `oil-plan` 的合并门禁，避免每改两行就跑一遍全量打包。
2. **常规排错 vs 系统化调试**：默认由 `oil-bug-fix` 处理；只有连续 2 轮定位假设失败、涉及并发/偶发故障或你明确点名时，才升级交给 `systematic-debugging`，并直接继承已有复现用例与已排除假设。
3. **架构诊断 → 真正动代码**：Matt 四件套负责“发现哪块边界糊了、怎么重新画接口和术语”，确认要动手改造后统一交回 `oil-plan` 锁改动范围，改完过 `oil-code-review`。
4. **检索工具不打架**：精确字面与报错用 `rg`，符号和调用链在存在 `.codegraph/` 时用 `CodeGraph`，概念与跨文档模糊检索在存在 `.zvec-grep/` 时用 `zvec-grep`，无索引自动回退原生工具，绝不擅自建索引。

---

## 五、包含的 15 个 Skill 清单

| 分层 | Skill 名称 | 来源（MIT） | 职责定位 |
| --- | --- | --- | --- |
| **统一总入口（1）** | `moclab-dev` | 本仓库维护 | 显式总调度入口、检索优先级、冲突仲裁与阶段停止点 |
| **研发主流程与治理（7）** | `oil-explore`、`oil-research`、`oil-plan`、`oil-delegate`、`oil-code-review`、`oil-bug-fix`、`oil-govern` | [oil-oil/oil-dev-skills](https://github.com/oil-oil/oil-dev-skills) | 摸底探索、仓外一手调研、按规模分级规划、跨 CLI 派单、脚本兜底审查、根因排错与里程碑仓库治理 |
| **架构诊断与设计品味（4）** | `improve-codebase-architecture`、`codebase-design`、`domain-modeling`、`grilling` | [mattpocock/skills](https://github.com/mattpocock/skills) | 架构热点诊断与 HTML 报告、深模块设计词汇、领域词汇与 ADR、重大取舍多轮追问 |
| **交付硬纪律（3）** | `systematic-debugging`、`test-driven-development`、`verification-before-completion` | [obra/superpowers](https://github.com/obra/superpowers) | 疑难故障系统调试、单行为红绿 TDD、声称完成前强制实跑验证 |

---

## 六、上游同步与更新检测（维护者说明）

本仓库通过 [upstream.json](upstream.json) 锁定三个上游仓库的同步提交与子目录映射：

- **自动检测与 PR 同步**：GitHub Actions（[.github/workflows/sync-upstream.yml](.github/workflows/sync-upstream.yml)）每周一自动检查上游是否有新提交，也支持在 Actions 页面随时手动触发。检测到更新后会自动拉取 14 个精选目录的新版本并提 Pull Request（附上游 commit 变更列表），审核合并后即完成同步。
- **本地手动检查 / 同步**：
  ```bash
  # 仅检查上游是否有更新（不修改文件）
  python3 scripts/sync-upstream.py --check

  # 拉取上游最新提交同步进 skills/ 并更新 THIRD_PARTY_NOTICES.md
  python3 scripts/sync-upstream.py --latest
  ```

---

## 七、开源协议与致谢

本仓库新增的路由入口（`skills/moclab-dev/`）与同步脚本采用 MIT 协议。14 个上游 Skill 均保留原作者版权与 MIT 协议，完整同步提交与许可全文见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。感谢 [oil-oil](https://github.com/oil-oil/oil-dev-skills)、[Matt Pocock](https://github.com/mattpocock/skills) 与 [Jesse Vincent 及 Superpowers 贡献者](https://github.com/obra/superpowers)。
