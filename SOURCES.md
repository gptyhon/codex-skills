# 来源、版本和改动

本仓库将不同作者的技能组合为可安装的 Codex 目录。各上游保留其权利和许可。对应包内保留或补入许可文本。原始英文指南中的工具、版本或示例可能随时间改变。

| 来源 | 收录内容 | 许可与调整 |
| --- | --- | --- |
| [cloudflare/skills](https://github.com/cloudflare/skills/tree/cbf893b954222276bf1af57e5f23379231e0efb9/skills) | cf-cli、cloudflare、cloudflare-app-bootstrap、cloudflare-one、durable-objects、frameworks-on-cloudflare、gateway-workers、nextjs-on-cloudflare、web-perf、workers-best-practices、workers-development、workers-profiling、wrangler | Apache-2.0。保留原技能文件，另加调用策略和上游许可证。 |
| [mizchi/skills](https://github.com/mizchi/skills/tree/333f64154b9466d3f91cc5676c1f63e2d170f4a4) | e2e、formal、frontend、refactoring、task-based-eval | 这五个目录无单独许可文件，按[该提交 README 的默认 MIT 声明](https://github.com/mizchi/skills/blob/333f64154b9466d3f91cc5676c1f63e2d170f4a4/README.md#license)附 MIT 文本。frontend 增加本地 Node 24 回退，refactoring 另附其引用的 pstack 许可。 |
| [mizchi/vlmkit](https://github.com/mizchi/vlmkit/tree/a706220d66e6dbd7515b8379ef985c3f13ba4844/skills/vlmkit) | vlmkit 0.30.0 | MIT。改为一个手动入口，13 份内部指南使用 GUIDE.md。适配独立 CLI，另附可选 npm 锁文件。 |
| [poteto/how](https://github.com/poteto/how/tree/b1ef42969ea7a2bb50aa26c2480274828a0385e7/skills/how) | how | MIT。使用 Codex 兼容的代码探索流程。 |
| [cursor/plugins · pstack](https://github.com/cursor/plugins/tree/6ddd43568b1b1629fa4a51a7e834324e8fae88eb/pstack) | statechart、create-verification-skill、automate-me | MIT。适配 Codex 工作流和授权范围。statechart 的测试数据来自公开上游。 |
| [ibelick/skills](https://github.com/ibelick/skills/tree/9cbc21ecaadc099e4ba6478b051b615cbe9d066a/skills/extract-taste) | extract-taste | MIT。保留 HTML 样板和测量脚本。 |
| [Learnmore-smart/software-craft-glossary](https://github.com/Learnmore-smart/software-craft-glossary/tree/c2de6c28d3e2eafcc8226e74880d3a00e22ff4ba) | software-craft-glossary | MIT。保留词条、参考资料、上游文档资产和自检脚本。 |
| [DannyMac180/skills](https://github.com/DannyMac180/skills/tree/3640174a81ca8313ce3c2bfceefa3698c12b2827/be-delusional) | be-delusional | MIT。适配 Codex 触发方式。 |
| [KKKKhazix/khazix-skills](https://github.com/KKKKhazix/khazix-skills/tree/1cff16da300db915032a213b28bc7fbe91784986/neat-freak) | neat-freak 4.0.0 | MIT。保留对会话进度目录的排除与符号链接保护。 |

## 本地整理的内容

- pair 是中文结对协作约定。manage-taskboard 为通用客户端说明。mp-diagnose 为脱敏离线实现，示例全部为合成数据。
- 调用策略由本集合统一设置，列表见 [skills.json](skills.json)。部分技能的正文描述了选中后会自动执行的子步骤，是否允许隐式选中以各自的 agents/openai.yaml 为准。
- 使用外部命令、浏览器或服务时，遵循其各自的许可和访问要求。可选运行时通过包管理器取得，仓库不含运行时二进制文件。
