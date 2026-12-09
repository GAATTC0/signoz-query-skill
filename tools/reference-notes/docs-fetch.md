支持官方完整 URL、/docs/ 路径及 .md 地址；都归一化到同一页面。heading 支持章节 ID 或标题，也可以使用 URL 的片段。

先通过网页搜索定位 signoz.io/docs/ 页面，再读取文档。每次请求官方 Markdown，返回 meta.sourceUrl、meta.fetchedAt 和 data.last_fetched_at；不保存本地快照，不需要 SigNoz 业务配置或 API Key。

网络错误返回 NETWORK_ERROR，页面不存在返回 DOC_NOT_FOUND，站点异常或非 Markdown 响应返回 UPSTREAM_ERROR。

章节不存在时根据 HEADING_NOT_FOUND.details.available_headings 选择。全文或章节不做隐藏截断；内容较长时使用 --output-file。
