# Codex 技能包

30 个用户级技能，**10 个允许自动匹配，20 个仅在输入 `$技能名` 时加载**。包含指令、参考资料、配套检查脚本和调用策略。适合在另一台电脑上复用这套开发工作流。

[自动技能](#自动匹配) · [手动技能](#手动调用) · [外部工具](#外部工具和限制) · [上游来源及许可](SOURCES.md)

## 给另一台 Codex 的指令

复制下面这段给目标电脑上的 Codex 即可。

```text
帮我把 https://github.com/gptyhon/codex-skills 的 30 个技能安装到当前用户。
先查看 README.md 和 install.py，在临时目录克隆并运行安装预览。
使用 Python 3.9+ 执行 install.py --apply，跳过已有同名技能，不覆盖我的配置。
安装后用 install.py --verify 和 Codex 的技能清单核验，分别汇报新装、跳过、差异和加载错误。
保留 10 个自动、20 个手动的默认分组。先不要安装可选依赖，不连接外部业务服务。
```

## 自己安装

需要 Python 3.9 或更新版本。可以直接[下载 ZIP](https://github.com/gptyhon/codex-skills/archive/refs/heads/main.zip) 并解压，也可以用 Git。

```sh
git clone https://github.com/gptyhon/codex-skills.git
cd codex-skills
python3 install.py
python3 install.py --apply
python3 install.py --verify
```

Windows 可将 `python3` 换成 `py -3`。安装器只用 Python 标准库，不联网，不运行技能中的脚本。下载完成后可以离线安装。

| 命令 | 效果 |
| --- | --- |
| `python3 install.py` | 预览目标目录、已有技能和准备新增的技能。 |
| `python3 install.py --apply` | 只补齐缺少的技能。默认写入当前用户的 `~/.codex/skills/`，设置了 `CODEX_HOME` 时写到其 `skills/` 子目录。 |
| `python3 install.py --apply --only pair e2e vlmkit` | 只装指定的三个，命令行里不加美元符号。 |
| `python3 install.py --verify` | 核对目标目录的文件内容是否和仓库一致。可用 `--only` 缩小范围。 |
| `python3 install.py --dest ./trial-skills --apply` | 试装到独立目录，只在该目录内查重，不影响全局配置。 |

**同名保护**　默认同时检查目标目录和 `~/.agents/skills`。发现同名目录或同名入口就跳过。若原件在另一个目录、版本或调用方式不同，核验可能显示 `missing-or-different`。先检查预览中列出的原件，安装器不会删除或替换它。重复执行安装也不会升级已有技能。

**检查加载**　安装后新开一个 Codex 对话，试试 `$pair 我想改一个预约流程，先讨论，不改文件。` 在空白用户环境中，预期有 30 个独立技能，普通任务可自动匹配其中 10 个。仅手动技能要点名才会加载。系统、插件和项目自带技能另计。

## 自动匹配

| 技能 | 适合的任务 |
| --- | --- |
| [how](skills/how/) | 沿代码和调用链解释一个功能如何运行。 |
| [refactoring](skills/refactoring/) | 评估改动影响，验证跨模块的关键假设。 |
| [e2e](skills/e2e/) | 编写、审查 Playwright 测试，排查偶发失败。 |
| [neat-freak](skills/neat-freak/) | 项目文档、约定与实现对齐。跳过会话进度目录。 |
| [mp-diagnose](skills/mp-diagnose/) | 只读核对脱敏的公众号采集记录，区分失败、跳过、缺图和恢复。 |
| [cloudflare](skills/cloudflare/) | 选择合适的 Cloudflare 产品和开发方式。 |
| [cf-cli](skills/cf-cli/) | 使用 cf CLI 查询与操作平台资源。 |
| [wrangler](skills/wrangler/) | 维护已有 Wrangler 配置的项目。 |
| [workers-best-practices](skills/workers-best-practices/) | Workers 实现和工程审查。 |
| [workers-development](skills/workers-development/) | Workers 本地开发和调试。 |

## 手动调用

把第一列的名称和任务描述放在同一条 Codex 消息里。技能可被选中不代表已配置其外部服务。

| 调用 | 示例 |
| --- | --- |
| [`$pair`](skills/pair/) | 跟我梳理取消预约后的候补规则，先讨论异常分支。 |
| [`$automate-me`](skills/automate-me/) | 根据我指定的两个例子起草协作偏好，不安装。 |
| [`$be-delusional`](skills/be-delusional/) | 把“加快首屏”改成有数字目标、约束和验收方法的提示词。 |
| [`$manage-taskboard`](skills/manage-taskboard/) | 只读查询看板上可能重复的工作项。 |
| [`$software-craft-glossary`](skills/software-craft-glossary/) | 用具体可测的因素解释为什么点击反应显得慢。 |
| [`$extract-taste`](skills/extract-taste/) | 从给出的参考图提取配色、字级和动效，做独立样板。 |
| [`$frontend`](skills/frontend/) | 只读检查组件职责、重复渲染和缓存失效。 |
| [`$vlmkit`](skills/vlmkit/) | 检查手机页面溢出、悬停过渡和截图差异。 |
| [`$web-perf`](skills/web-perf/) | 测量首屏和交互耗时，按证据排序。 |
| [`$statechart`](skills/statechart/) | 给结账流程画状态图，包含失败和重试。 |
| [`$formal`](skills/formal/) | 对库存上限建立小模型，寻找超卖的反例。 |
| [`$create-verification-skill`](skills/create-verification-skill/) | 给项目建立可重复执行的离线验收流程。 |
| [`$task-based-eval`](skills/task-based-eval/) | 设计两版操作指南的对照实验，先给计划。 |
| [`$cloudflare-app-bootstrap`](skills/cloudflare-app-bootstrap/) | 在已有 Workers 项目中验证本地数据库绑定。 |
| [`$cloudflare-one`](skills/cloudflare-one/) | 规划内网站点的身份和访问流程。 |
| [`$durable-objects`](skills/durable-objects/) | 设计多人房间中的状态同步与断线重连。 |
| [`$frameworks-on-cloudflare`](skills/frameworks-on-cloudflare/) | 评估现有 Vite 项目如何适配 Workers。 |
| [`$gateway-workers`](skills/gateway-workers/) | 审查 Gateway HTTP Forward 的请求处理。 |
| [`$nextjs-on-cloudflare`](skills/nextjs-on-cloudflare/) | 评估 Next.js 迁移路线。 |
| [`$workers-profiling`](skills/workers-profiling/) | 依据运行采样查找 Worker 的 CPU 和内存热点。 |

## 外部工具和限制

- **公众号诊断**采用公开离线版。只处理主动提供的脱敏文本或结构化样本，不含远程探针、账号、真实记录和访问配置。可试运行 `python3 -I -B skills/mp-diagnose/scripts/check.py skills/mp-diagnose/references/sample.json`。
- **任务看板**提供通用 taskctl 操作指南。另一台电脑需要自己的客户端和看板连接。未附带服务或登录凭据。
- **前端与测试**按需准备 Node.js 24+、Playwright 和 Chromium。部分脚本需要 Bash。正式模型检查还需对应的 TLC、Lean 或 Z3 等工具。任务评估需要支持独立 Agent 的环境。浏览器、云服务和模型账号不随仓库迁移。
- **Cloudflare** 按项目约定选 CLI。已有 Wrangler 配置时用 Wrangler，其余用 cf CLI。实际访问云端需要你自己的账号和授权。
- **技能范围**只收录这套用户级清单。没有复制聊天历史、用户记忆、项目配置、Codex 登录状态或第三方插件。使用前请审阅技能说明以及准备执行的脚本。

### 可选的 vlmkit 环境

有可用的 vlmkit 0.30.0 或兼容的新版本时可直接使用。新设备需要该工具时，先把 Node.js 24+ 和 npm 放到 PATH，再在仓库根目录执行以下命令。

```sh
python3 tools/setup_vlmkit.py --chromium
```

脚本使用锁文件和 `npm ci --ignore-scripts`，在已安装的 `vlmkit/runtime/` 内准备命令行依赖。带 `--chromium` 会让 Playwright 安装或复用 Chromium。两步都可能联网。不会改动业务项目的 package.json 或全局 Node。只想安装依赖时省略 `--chromium`。试装时传入与安装器相同的 `--dest`。

## 仓库自检

```sh
python3 -I -B tests/test_install.py -v
```

自检在临时目录测试预览、安装、校验、重复执行、冲突与单项选择。各技能来源、改动和许可见 [SOURCES.md](SOURCES.md)。
