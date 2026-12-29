---
name: manage-taskboard
description: "仅在明确调用 $manage-taskboard 时，使用已有的 taskctl 连接任务看板，查重、管理项目、工单、依赖和评论。"
---

# 任务看板

## 先定位

1. 确认当前机器有 taskctl，查看 `taskctl --help`。若缺少客户端、登录状态或项目映射，说明缺少哪一项。不要猜测 API 地址或自动安装同名包。
2. 使用 `taskctl context current --json` 核对工作区和项目。需要时使用 `taskctl project list --json`。有多个匹配时请用户指定。
3. 运行 `taskctl issue list --project PROJECT_ID --json`，阅读标题、状态和详情。已有同一任务时优先补充，避免创建重复工单。把大任务的子项与跨任务阻塞关系区分开。
4. 检查 `taskctl issue get ID --json` 和 `taskctl comment list ID --json`，给出有证据的结论。命令不兼容时以当前客户端帮助为准。

## 按授权操作

- 查询时保持只读。创建、编辑、改变状态、建立依赖和发表评论按用户授权执行。不要把凭据、私人地址、原始日志贴到工单上。
- 写之前获取最新工单及版本号。按子命令帮助使用 `--if-version` 避免覆盖他人更新。遇到版本冲突先重读并保留已有信息。保留客户端提供的会话归属。
- 开始实施后按看板规则进入 in_progress。实际验证后记录结果和残留风险，再转入 in_review。由用户确认是否完成验收。
- 写后读回并核实。返回工单编号、已完成的动作和仍待确认的事项。不能连接服务时可以给出待办草稿，明确尚未提交。
