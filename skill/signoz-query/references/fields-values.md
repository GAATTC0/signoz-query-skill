# 发现字段观察值

命令：fields values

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
| name | --name | string | 必填 | 字段名称，如 service.name |

--input 接收 JSON 文件或 -（stdin）；只有显式 CLI 参数覆盖文件。--output-file 保存完整 JSON。
布尔参数传 true／false；数组可用 JSON 字符串，字段数组也支持逗号分隔。

## 示例

列出日志服务名

```json
{
  "signal": "logs",
  "name": "service.name",
  "fieldContext": "resource",
  "limit": 20
}
```

## 查询指引

先确定字段名称和上下文，再查询观察值；字段有歧义时传 fieldContext。观察值属于当前环境，不能直接拿另一个环境的值使用。

本命令没有时间窗口。complete=false 时缩小条件或提高 limit；不以空列表断言指定时间段无数据。
