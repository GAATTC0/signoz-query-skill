# 搜索日志记录

命令：logs search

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
| severity | --severity | string | null | 严重等级前缀，忽略大小写，例如 WARN 匹配 WARNING |
| searchText | --search-text | string | null | 文本匹配；默认仅 body |
| searchScope | --search-scope | string | "body" | 文本搜索范围 |
| source | --source | string | null | audit 查询审计事件；省略查询应用日志 |

--input 接收 JSON 文件或 -（stdin）；只有显式 CLI 参数覆盖文件。--output-file 保存完整 JSON。
布尔参数传 true／false；数组可用 JSON 字符串，字段数组也支持逗号分隔。

## 示例

搜索最近半小时错误日志

```json
{
  "timeRange": "30m",
  "severity": "ERROR",
  "limit": 20
}
```

## 查询指引

先发现当前环境的字段和服务值。service 快捷参数精确匹配资源属性；searchText 默认只搜索 body，正文没有的内容可按实际字段改用 attribute 或 all。

续查固定首次 meta.window 的毫秒 start/end，并使用 meta.pagination.nextOffset。hasMore=null 只表示满页且后端没有明确后续状态。指定 selectFields 后返回选中字段，否则返回完整记录。
