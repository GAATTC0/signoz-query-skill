# 列出窗口内活跃 Trace 服务

命令：services list

需要环境：是，显式传 --env

## 参数

| JSON 名称 | CLI 选项 | 类型 | 默认值／必填 | 说明 |
| --- | --- | --- | --- | --- |
| start | --start | string | null | RFC 3339（含时区）、Unix 毫秒或 now-2h；优先于 timeRange |
| end | --end | string | null | 显式结束时间，需要同时提供 start |
| timeRange | --time-range | string | "6h" | 相对窗口：s/m/h/d/w，例如 30m；不指定 start 时生效 |
| limit | --limit | integer | 50 | 每页服务数，上限 1000 |
| offset | --offset | integer | 0 | 本地按 serviceName 稳定排序后跳过的数量 |

--input 接收 JSON 文件或 -（stdin）；只有显式 CLI 参数覆盖文件。--output-file 保存完整 JSON。
布尔参数传 true／false；数组可用 JSON 字符串，字段数组也支持逗号分隔。

## 示例

列出活跃服务

```json
{
  "timeRange": "6h",
  "limit": 50
}
```

## 查询指引

服务列表表示窗口内活跃的 Trace 服务，缺少某服务不代表该服务没有日志。服务接口需要纳秒字符串，CLI 从统一毫秒窗口转换。

分页先按 serviceName 稳定排序，再使用 offset/limit；续页固定首次窗口。指标单位保留后端定义。
