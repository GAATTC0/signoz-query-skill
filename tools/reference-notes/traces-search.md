默认 raw 每行一个 span；requestType=trace 每行一条 Trace。请求数统计应使用入口／根 span 条件，不能把所有 span 当作请求。

minDuration/maxDuration 支持带单位字符串，裸数值按纳秒。error=false 是有效筛选，不等同于省略参数。续查保持首次 meta.window 不变。
