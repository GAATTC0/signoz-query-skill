# SigNoz CLI

通过 Python 直接查询 SigNoz，提供日志、Trace、字段、服务和在线官方文档共 9 个命令。面向 Agent 使用的 Skill 位于 skill/signoz-query；设计见 [架构设计](docs/architecture-design.md)。

## 本地使用

支持 Python 3.11–3.14。以系统兼容的 Python 创建虚拟环境，安装根目录锁文件：

```text
python -m venv skill/signoz-query/.venv
<venv-python> -m pip install -r requirements.lock
<venv-python> skill/signoz-query/scripts/signoz_cli.py doctor
<venv-python> skill/signoz-query/scripts/signoz_cli.py commands
<venv-python> skill/signoz-query/scripts/signoz_cli.py describe logs.search --json
```

Windows 的解释器为 skill/signoz-query/.venv/Scripts/python.exe；Linux/macOS 为 skill/signoz-query/.venv/bin/python。跨目录调用时使用入口的绝对路径。

通过 config set --env work --input - 从标准输入保存 URL、apiKey。真实配置保存在 skill 根目录 config.json，并被 Git 和发布包排除。

```text
<venv-python> <entry> config list
<venv-python> <entry> config check --env work
<venv-python> <entry> --env work logs search --time-range 30m --limit 20
<venv-python> <entry> --env work traces get --trace-id <trace-id>
<venv-python> <entry> docs fetch --url /docs/logs-management/logs-api/overview/
```

JSON 输入用 --input 文件或 --input -，显式 CLI 参数覆盖 JSON 字段。--output-file 保存完整结果；meta 返回固定时间窗口、分页状态、实际限制与后端元信息。错误写 stderr，携带稳定错误码和非零退出码。

## 维护与交付

```text
<venv-python> tools/generate_references.py
<venv-python> tools/package_skill.py
```

metadata/tools 中的参数定义是唯一契约来源。生成器同步 schema、索引和参数文档，调查指引维护在 tools/reference-notes。文档搜索由 Agent 的网页搜索完成，docs fetch 按需获取官方 Markdown。打包工具输出通用 ZIP，不包含配置、虚拟环境、缓存或文档数据库。

package_skill.py --install-to 安装目录可更新已有副本，保留本机 config.json 和 .venv。安装和更新不自动安装依赖。开发进展和验收结果见 [实施记录](docs/implementation.md)。
