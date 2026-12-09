每个匹配 span 都参与统计。统计服务请求数或延迟时限定 isEntryPoint=true OR isRoot=true，再添加服务等条件。

duration_nano 的聚合值仍为纳秒；百分比、速率和窗口聚合含义分别解释，不将采样时序百分位再平均后称作整个窗口的百分位。
