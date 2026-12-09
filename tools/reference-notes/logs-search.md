先发现当前环境的字段和服务值。service 快捷参数精确匹配资源属性；searchText 默认只搜索 body，正文没有的内容可按实际字段改用 attribute 或 all。

续查固定首次 meta.window 的毫秒 start/end，并使用 meta.pagination.nextOffset。hasMore=null 只表示满页且后端没有明确后续状态。指定 selectFields 后返回选中字段，否则返回完整记录。
