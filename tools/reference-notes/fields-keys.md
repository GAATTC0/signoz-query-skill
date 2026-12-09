字段发现读取保留的元信息，不受日志或 Trace 的查询时间窗口限制。优先查询 resource 字段；属性用 attribute 上下文，避免旧 tag 名称。

complete=false 时缩小 searchText／fieldContext，或提高 limit。complete 缺失时完整性未知，不自行推断为完整。
