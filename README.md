# MocLab Dev Skills

让编码 Agent 根据眼前的任务，在 Oil Dev、Matt Pocock 和 Superpowers 中选择合适的入口。MocLab 维护调用规则和安装组合，14 个上游 Skill 直接从原作者仓库安装。

## 安装

```sh
git clone https://github.com/Zhong0118/moclab-dev-skills.git
cd moclab-dev-skills
sh install.sh
```

脚本通过 `npx skills` 做用户级安装，未指定宿主时由 CLI 自行选择。在 Codex 和 Claude Code 中都要使用，请运行 `sh install.sh codex claude-code`。需要 Git、Node.js/npm 与可运行 POSIX shell 的环境；Oil 的辅助脚本还需要 Python 3.10+。选择跨 CLI 委派时，目标 CLI 需另行安装并完成登录。

安装脚本按已核对的上游提交下载三个包，只选所需子项，最后安装本仓库的 [moclab-dev](skills/moclab-dev/SKILL.md)。执行中途中断可以重跑。进入能发现新 Skill 的会话后，可直接点名 `moclab-dev`。宿主对自然语言触发的支持有所不同。

已经具备全部上游依赖的用户，也可以用 `npx skills add Zhong0118/moclab-dev-skills --global --skill moclab-dev` 单独安装入口。

## 使用

- “用 moclab-dev 带我读懂便签保存流程，只看源码，告诉我从哪里点进去。” 项目有 CodeGraph 时可用现有索引，其他项目也可以用文件检索完成。
- “用 moclab-dev 比较这两种编辑器方案，再让我的另一个 CLI 只读评审结论。” 先用仓外一手资料做选型，再按指定的角色交接。
- “用 moclab-dev 修这个偶发的草稿丢失问题。我需要先看到一个失败测试。” 负责排错的 Skill 定位原因，TDD 约束局部测试，最后按实际运行的结果验收。

## 上游

- [Oil Dev](https://github.com/oil-oil/oil-dev-skills) 提供七个开发流程入口。
- [Matt Pocock](https://github.com/mattpocock/skills) 提供架构诊断、设计词汇、领域建模和方案追问。
- [Superpowers](https://github.com/obra/superpowers) 提供系统调试、测试驱动开发和完成前验证。

三个上游项目各自使用 MIT 许可证，作者与许可证随原项目保留。本仓库的新增内容是流程组合与安装脚本。
