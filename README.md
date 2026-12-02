# MocLab Dev Skills

一套精简、零冲突的编码 Agent 开发工作流合集：由 1 个 MocLab 路由入口（`moclab-dev`）和 14 个精选自 MIT 上游仓库的子 Skill 组成，直接同步在 `skills/` 目录中，**一行 `npx skills add` 即可全量安装**，无需克隆仓库或运行 shell 脚本。

## 一行安装

```bash
npx skills add Zhong0118/moclab-dev-skills -g
```

如果只需要其中的某几个 Skill，可以通过 `--skill` 指定：

```bash
npx skills add Zhong0118/moclab-dev-skills -g --skill moclab-dev --skill oil-govern
```

> **环境要求**：`oil-*` 附带的确定性检查脚本依赖 Python 3.10+（仅标准库，无第三方依赖）。使用 `oil-delegate` 跨 CLI 委派时，目标 CLI（如 Claude Code / Codex）需在本机单独安装并登录。

## 包含的 15 个 Skill

| 分层 | Skill 名称 | 来源（MIT） | 职责定位 |
| --- | --- | --- | --- |
| **统一路由入口（1）** | `moclab-dev` | 本仓库维护 | 按当前意图在下方 14 个子 Skill 间路由，协调 CodeGraph 检索、TDD 与审查交接 |
| **研发主流程与治理（7）** | `oil-explore`、`oil-research`、`oil-plan`、`oil-delegate`、`oil-code-review`、`oil-bug-fix`、`oil-govern` | [oil-oil/oil-dev-skills](https://github.com/oil-oil/oil-dev-skills) | 摸底探索、仓外一手调研、按规模分级规划、跨 CLI 派单、脚本兜底审查、根因排错与里程碑仓库治理 |
| **架构诊断与设计品味（4）** | `improve-codebase-architecture`、`codebase-design`、`domain-modeling`、`grilling` | [mattpocock/skills](https://github.com/mattpocock/skills) | 架构热点诊断与 HTML 报告、深模块设计词汇、领域词汇与 ADR、重大取舍多轮追问 |
| **交付硬纪律（3）** | `systematic-debugging`、`test-driven-development`、`verification-before-completion` | [obra/superpowers](https://github.com/obra/superpowers) | 反复修不好时的系统调试、单行为红绿 TDD、声称完成前强制实跑验证 |

## 使用示例

安装完成后，在新会话中可直接点名 `moclab-dev` 或对应的子 Skill：

- `用 moclab-dev 梳理当前仓库的核心模块、调用链与测试入口（只读，不要改代码）`
- `用 moclab-dev 规划并实现这个跨模块功能，完成后做独立 diff 审查`
- `用 improve-codebase-architecture 扫描当前仓库的结构退化与浅模块并生成报告`
- `用 oil-govern 体检当前仓库的大文件、文档新鲜度与未合并分支`

## 上游同步与更新检测（维护者说明）

本仓库通过 [upstream.json](upstream.json) 锁定三个上游仓库的同步提交与子目录映射：

- **自动检测与 PR 同步**：GitHub Actions（[.github/workflows/sync-upstream.yml](.github/workflows/sync-upstream.yml)）每周一自动检查上游是否有新提交，也可以在 Actions 页面手动触发。检测到更新后会自动拉取 14 个精选目录的新版本并提 Pull Request（附上游 commit 变更列表），审核合并后即完成同步。
- **本地手动检查 / 同步**：
  ```bash
  # 仅检查上游是否有更新（不修改文件）
  python3 scripts/sync-upstream.py --check

  # 拉取上游最新提交同步进 skills/ 并更新 THIRD_PARTY_NOTICES.md
  python3 scripts/sync-upstream.py --latest
  ```

## 开源协议与致谢

本仓库新增的路由入口（`skills/moclab-dev/`）与同步脚本采用 MIT 协议。14 个上游 Skill 均保留原作者版权与 MIT 协议，完整同步提交与许可全文见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。感谢 [oil-oil](https://github.com/oil-oil/oil-dev-skills)、[Matt Pocock](https://github.com/mattpocock/skills) 与 [Jesse Vincent 及 Superpowers 贡献者](https://github.com/obra/superpowers)。
