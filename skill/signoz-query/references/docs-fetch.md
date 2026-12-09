# 联网获取官方文档及章节

命令：docs fetch

需要环境：否

## 参数

| JSON 名称 | CLI 选项 | 类型 | 默认值／必填 | 说明 |
| --- | --- | --- | --- | --- |
| url | --url | string | 必填 | 官方文档 URL 或 /docs/ 路径；兼容 .md 地址 |
| heading | --heading | string | null | 可选章节 ID 或标题；省略时返回全文 |

--input 接收 JSON 文件或 -（stdin）；只有显式 CLI 参数覆盖文件。--output-file 保存完整 JSON。
布尔参数传 true／false；数组可用 JSON 字符串，字段数组也支持逗号分隔。

## 示例

读取日志 API 文档

```json
{
  "url": "/docs/logs-management/logs-api/overview/"
}
```

## 查询指引

支持官方完整 URL、/docs/ 路径及 .md 地址；都归一化到同一页面。heading 支持章节 ID 或标题，也可以使用 URL 的片段。

先通过网页搜索定位 signoz.io/docs/ 页面，再读取文档。每次请求官方 Markdown，返回 meta.sourceUrl、meta.fetchedAt 和 data.last_fetched_at；不保存本地快照，不需要 SigNoz 业务配置或 API Key。

网络错误返回 NETWORK_ERROR，页面不存在返回 DOC_NOT_FOUND，站点异常或非 Markdown 响应返回 UPSTREAM_ERROR。

章节不存在时根据 HEADING_NOT_FOUND.details.available_headings 选择。全文或章节不做隐藏截断；内容较长时使用 --output-file。
