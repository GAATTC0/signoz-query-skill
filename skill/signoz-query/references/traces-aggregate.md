# 聚合 span 计数和时长

命令：traces aggregate

需要环境：是，显式传 --env

## 参数

| JSON 名称 | CLI 选项 | 类型 | 默认值／必填 | 说明 |
| --- | --- | --- | --- | --- |
| start | --start | string | null | RFC 3339（含时区）、Unix 毫秒或 now-2h；优先于 timeRange |
| end | --end | string | null | 显式结束时间，需要同时提供 start |
| timeRange | --time-range | string | "1h" | 相对窗口：s/m/h/d/w，例如 30m；不指定 start 时生效 |
| filter | --filter | string | null | Query Builder 筛选表达式 |
| service | --service | string | null | 精确匹配资源属性 service.name |
| operation | --operation | string | null | 精确匹配 span name |
| error | --error | boolean | null | 筛选 has_error，支持显式 false |
| minDuration | --min-duration | string | null | 最小时长，字符串带单位如 500ms，数值按纳秒 |
| maxDuration | --max-duration | string | null | 最大时长，字符串带单位如 2s，数值按纳秒 |
| queryType | --query-type | string | "builder_query" | 普通 builder_query；首版 builder_ai_query 返回 UNSUPPORTED_FEATURE |
| aggregations | --aggregations | array | 必填 | 聚合表达式或表达式数组，如 count()、p99(duration_nano) |
| groupBy | --group-by | array | null | 分组字段列表 |
| having | --having | string | null | 聚合后的筛选表达式 |
| functions | --functions | json | null | 后置函数数组，每项包含 name 和可选 args |
| requestType | --request-type | string | "scalar" | scalar 为窗口聚合，time_series 为时间序列 |
| stepInterval | --step-interval | string | null | 时间序列步长，整数秒或带单位的整秒时长 |
| limit | --limit | integer | 100 | 最大分组数，上限 10000 |
| orderBy | --order-by | string | null | 聚合表达式或分组键，默认按首个聚合表达式 desc |

--input 接收 JSON 文件或 -（stdin）；只有显式 CLI 参数覆盖文件。--output-file 保存完整 JSON。
布尔参数传 true／false；数组可用 JSON 字符串，字段数组也支持逗号分隔。

## 示例

统计入口请求及 p99

```json
{
  "timeRange": "1h",
  "filter": "isEntryPoint = true OR isRoot = true",
  "aggregations": [
    "count()",
    "p99(duration_nano)"
  ]
}
```

## 查询指引

每个匹配 span 都参与统计。统计服务请求数或延迟时限定 isEntryPoint=true OR isRoot=true，再添加服务等条件。

duration_nano 的聚合值仍为纳秒；百分比、速率和窗口聚合含义分别解释，不将采样时序百分位再平均后称作整个窗口的百分位。
