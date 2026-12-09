# SigNoz Query Skill 实施记录

## 交付范围

已实现 9 个业务命令：日志搜索与聚合、Trace 搜索与聚合、按 ID 获取 Trace、字段键与值查询、服务列表，以及联网获取官方文档和章节。

入口位于 skill/signoz-query/scripts/signoz_cli.py，支持 Python 3.11–3.14。交付方式为包含源码、命令契约、使用指引的 ZIP；pyproject.toml 记录项目属性，运行依赖统一维护在 requirements.lock。

## 实现要点

- metadata/tools 是参数定义的唯一来源，动态生成 CLI 参数、输入 schema 和参考文档。显式 CLI 参数覆盖 JSON 输入，保留 false 和 0。
- commands、describe、version、doctor 使用标准库完成发现和诊断；业务模块按命令加载。
- 版本统一维护在 scripts/signoz_cli/__init__.py，版本命令与打包脚本共用；来源与改写说明合并到 LICENSE。
- config/config.json 是查询脚本和配置命令的唯一配置来源，保存安装副本的多环境配置，支持原子更新，查询多环境时要求明确选择，输出只包含配置摘要。
- 日志和 Trace 使用 v5 查询接口，字段使用 v1 接口，服务使用 v2 接口。时间统一转换，服务接口发送纳秒字符串。
- 结果统一输出 JSON，保留实际时间窗口、后端元信息和分页状态；未知后续页标记为 null。完整结果可保存到文件，stdout 返回文件位置和结构摘要。
- 官方文档由 Agent 通过网页搜索定位，docs fetch 联网获取 Markdown，支持 URL 归一化和章节提取，返回来源及抓取时间。
- 默认附带 example 假配置，发布包始终生成假配置，排除真实认证信息、虚拟环境、缓存、诊断日志和文档数据库；更新保留 config/config.json 与 .venv，需要时迁移旧版根目录配置，并清理退役资源。

迁移参考为 signoz-mcp-server 的 21605bc87b077282c74914a4349713ae5f0632d2。目标接口版本为 SigNoz v0.131.0；首版对 AI builder 查询返回明确的不支持错误。

## work 环境验收

2026-12-09 在 Windows、Python 3.12.16 上完成连接检查和 8 个业务查询命令的只读验收。日志和 Trace 搜索、聚合使用同一固定窗口：2026-12-09 09:00:50 至 09:03:56，时区 UTC+8。

| 场景 | 结果 |
| --- | --- |
| 日志搜索、聚合 | 搜索返回记录和后端游标；选定服务窗口内聚合计数为 148452 |
| Trace 搜索、聚合 | error=false 查询成功；聚合计数为 62182，返回 p99 |
| 按 ID 获取 Trace | 0fd63bcd709136f6308cd261858a347f 返回 138 个 span，并生成父子层级 |
| 字段键、值查询 | 正常返回字段，保留后端 complete=false |
| 服务列表 | 返回总计 10 个服务，支持本地分页 |

CLI 功能验收覆盖安装更新、缺少依赖时的发现命令、多环境选择、参数覆盖、纳秒整数、固定窗口续查、分页未知状态、认证和权限错误、错误脱敏、文档获取与章节提取、损坏配置保护及 ZIP 内容检查。依赖一致性检查通过。

联网文档改造已验证官方 Markdown 全文和 URL 片段章节获取，并覆盖网络失败、404、503、HTML 响应和章节不存在的错误分类。安装更新确认旧版文档资源被清理，配置与虚拟环境保留。ZIP 从约 4.97 MB 缩小到约 60 KB。

配置目录改造已验证新路径读写、默认假配置识别、旧路径迁移、真实配置与虚拟环境保留、损坏配置保护，以及源码中含真实凭据时发布包仍只生成假配置。

## 生成与安装

使用项目虚拟环境的 Python 执行：

```text
python tools/generate_references.py
python tools/package_skill.py
python tools/package_skill.py --install-to <安装目录>/signoz-query
```

发布过程无需抓取官方文档。发布文件为 dist/signoz-query-0.1.0.zip。解压后在安装目录创建本机虚拟环境，按包内 requirements.lock 安装依赖，通过标准输入配置环境，再运行 config check。

## 后续验收

Linux、macOS 的运行验收待完成；work 后端的准确版本待独立核对。
