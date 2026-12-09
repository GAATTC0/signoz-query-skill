# 筛选、聚合与时间

筛选表达式直接传给所选 SigNoz；字段先在同一环境发现。相同字段有多个上下文时显式加 resource.、attribute.、log.、span. 前缀。快捷 service 参数构造 resource.service.name 精确筛选，与原 filter 用括号及 AND 组合。

```text
resource.service.name = 'example-service' AND severity_number >= 17
trace_id = '0123456789abcdef0123456789abcdef'
container.name EXISTS AND container.name != 'excluded'
(isEntryPoint = true OR isRoot = true) AND has_error = true
```

缺失字段也可能命中 !=、NOT IN 等否定条件；排除值时加 EXISTS。不要静默丢弃失败条件重查。

logs search 的 searchText 默认 body CONTAINS；attribute、resource、all 用后端 search()，扫描范围更大。severity 忽略大小写并按前缀匹配。audit 仅搜索 body，额外限定 event_name LIKE 'signoz.audit.%'，空结果可能是未启用审计。

aggregations 用完整表达式，多个表达式传数组，避免拆分函数中的逗号：

```json
{
  "aggregations": ["count()", "p99(duration_nano)"],
  "groupBy": ["resource.service.name"],
  "requestType": "time_series",
  "stepInterval": "30s"
}
```

普通 traces 聚合统计所有匹配 span；请求数量需限定入口／根 span。duration_nano 单位为纳秒。functions 除 timeShift 外只应用于 time_series。后端可能提高请求步长，使用 meta.backend.stepIntervals 和 notes 中实际值。

start/end 支持带时区 RFC 3339、Unix 秒／毫秒／微秒／纳秒及 now-2h；推荐毫秒。显式 end 必须同时提供 start。默认结束于当前时间，timeRange 支持 s/m/h/d/w。续页直接复用 meta.window 的毫秒数，避免相对窗口漂移。

日志默认 timestamp desc、id desc 稳定排序。span 默认 timestamp desc。满页但无后端游标时 hasMore=null；聚合没有 offset 续页，分组达到上限时提高 limit 或缩小查询。
