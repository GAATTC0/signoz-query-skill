已知 ID 时直接查询，无需先搜索 Trace ID 或填写时间窗口。data.spans 保留完整记录；hierarchy 用 span ID 表达根节点和子节点，避免复制 span 正文。

最多返回 1000 个 span；meta.possiblyTruncated=true 时不要声称 Trace 完整。业务失败可能只保存在自定义 error 属性和关联日志中，不能仅依据 has_error 判断。
