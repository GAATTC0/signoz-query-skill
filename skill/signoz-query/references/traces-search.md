# 搜索 span 或 Trace

命令：traces search

需要环境：是，显式传 --env

## 参数

| JSON 名称 | CLI 选项 | 类型 | 默认值／必填 | 说明 |
| --- | --- | --- | --- | --- |
| start | --start | string | null | RFC 3339（含时区）、Unix 毫秒或 now-2h；优先于 timeRange |
| end | --end | string | null | 显式结束时间，需要同时提供 start |
| timeRange | --time-range | string | "1h" | 相对窗口：s/m/h/d/w，例如 30m；不指定 start 时生效 |
| filter | --filter | string | null | Query Builder 筛选表达式 |
| service | --service | string | null | 精确匹配资源属性 service.name |
| limit | --limit | integer | 20 | 最大返回行数，上限 10000 |
| offset | --offset | integer | 0 | 跳过行数；续查固定首次 meta.window 的 start/end |
| orderBy | --order-by | string | null | 排序字段／表达式，可带 asc 或 desc，默认 desc |
| selectFields | --select-fields | array | null | 返回字段列表，最多 50 项；可用 resource./attribute./log./span. 指定上下文 |
| operation | --operation | string | null | 精确匹配 span name |
| error | --error | boolean | null | 筛选 has_error，支持显式 false |
| minDuration | --min-duration | string | null | 最小时长，字符串带单位如 500ms，数值按纳秒 |
| maxDuration | --max-duration | string | null | 最大时长，字符串带单位如 2s，数值按纳秒 |
| queryType | --query-type | string | "builder_query" | 普通 builder_query；首版 builder_ai_query 返回 UNSUPPORTED_FEATURE |
| requestType | --request-type | string | "raw" | raw 每行一个 span；trace 每行一条 Trace |

--input 接收 JSON 文件或 -（stdin）；只有显式 CLI 参数覆盖文件。--output-file 保存完整 JSON。
布尔参数传 true／false；数组可用 JSON 字符串，字段数组也支持逗号分隔。

## 示例

搜索错误 span

```json
{
  "timeRange": "1h",
  "error": true,
  "limit": 20
}
```

## 查询指引

默认 raw 每行一个 span；requestType=trace 每行一条 Trace。请求数统计应使用入口／根 span 条件，不能把所有 span 当作请求。

minDuration/maxDuration 支持带单位字符串，裸数值按纳秒。error=false 是有效筛选，不等同于省略参数。续查保持首次 meta.window 不变。
