# 发现字段名称

命令：fields keys

需要环境：是，显式传 --env

## 参数

| JSON 名称 | CLI 选项 | 类型 | 默认值／必填 | 说明 |
| --- | --- | --- | --- | --- |
| signal | --signal | string | 必填 | 字段信号类型；不是指标值查询 |
| fieldContext | --field-context | string | null | 字段上下文；字段属性用 attribute |
| metricName | --metric-name | string | null | signal=metrics 时限定指标名称 |
| source | --source | string | null | 字段源，仅用于后端支持的来源，如 metrics 的 meter |
| searchText | --search-text | string | null | 按子串匹配字段名或字段值 |
| limit | --limit | integer | null | 最多字段或观察值数量；省略时由后端决定 |
| fieldDataType | --field-data-type | string | null | 限定字段数据类型 |
| queryType | --query-type | string | "builder_query" | 普通字段或 AI 字段；首版不支持 AI 接口 |

--input 接收 JSON 文件或 -（stdin）；只有显式 CLI 参数覆盖文件。--output-file 保存完整 JSON。
布尔参数传 true／false；数组可用 JSON 字符串，字段数组也支持逗号分隔。

## 示例

发现日志资源字段

```json
{
  "signal": "logs",
  "fieldContext": "resource",
  "searchText": "service"
}
```

## 查询指引

字段发现读取保留的元信息，不受日志或 Trace 的查询时间窗口限制。优先查询 resource 字段；属性用 attribute 上下文，避免旧 tag 名称。

complete=false 时缩小 searchText／fieldContext，或提高 limit。complete 缺失时完整性未知，不自行推断为完整。
