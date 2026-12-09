# 聚合日志计数和趋势

命令：logs aggregate

需要环境：是，显式传 --env

## 参数

| JSON 名称 | CLI 选项 | 类型 | 默认值／必填 | 说明 |
| --- | --- | --- | --- | --- |
| start | --start | string | null | RFC 3339（含时区）、Unix 毫秒或 now-2h；优先于 timeRange |
| end | --end | string | null | 显式结束时间，需要同时提供 start |
| timeRange | --time-range | string | "1h" | 相对窗口：s/m/h/d/w，例如 30m；不指定 start 时生效 |
| filter | --filter | string | null | Query Builder 筛选表达式 |
| service | --service | string | null | 精确匹配资源属性 service.name |
| aggregations | --aggregations | array | 必填 | 聚合表达式或表达式数组，如 count()、p99(duration_nano) |
| groupBy | --group-by | array | null | 分组字段列表 |
| having | --having | string | null | 聚合后的筛选表达式 |
| functions | --functions | json | null | 后置函数数组，每项包含 name 和可选 args |
| requestType | --request-type | string | "scalar" | scalar 为窗口聚合，time_series 为时间序列 |
| stepInterval | --step-interval | string | null | 时间序列步长，整数秒或带单位的整秒时长 |
| limit | --limit | integer | 100 | 最大分组数，上限 10000 |
| orderBy | --order-by | string | null | 聚合表达式或分组键，默认按首个聚合表达式 desc |
| severity | --severity | string | null | 严重等级前缀 |
| source | --source | string | null | audit 查询审计事件 |

--input 接收 JSON 文件或 -（stdin）；只有显式 CLI 参数覆盖文件。--output-file 保存完整 JSON。
布尔参数传 true／false；数组可用 JSON 字符串，字段数组也支持逗号分隔。

## 示例

按服务统计日志数

```json
{
  "timeRange": "1h",
  "aggregations": [
    "count()"
  ],
  "groupBy": [
    "resource.service.name"
  ]
}
```

## 查询指引

先区分日志条数与请求数；count() 统计匹配日志行。groupBy 限制按分组数生效，不支持 offset 自动续页。

time_series 使用 meta.backend.stepIntervals 中的实际步长，后端可能提高请求值。functions 除 timeShift 外仅对 time_series 生效。
