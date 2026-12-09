<div align="center">

# SigNoz Query Skill

**用自然语言调查日志与 Trace，让 Agent 直接查询你的 SigNoz。**

[![Python](https://img.shields.io/badge/Python-3.11%E2%80%933.14-3776AB?logo=python&logoColor=white)](#运行要求)
[![Commands](https://img.shields.io/badge/Commands-9-0F766E)](#查询能力)
[![License](https://img.shields.io/badge/License-Apache--2.0-blue)](LICENSE)

面向 Codex 和支持本地 Skill 的 Agent · 只读查询 · 多环境配置 · 结构化结果

[快速开始](#快速开始) · [配置环境](#配置环境) · [使用示例](#使用示例) · [安装与更新](#安装与更新) · [开发维护](#开发维护)

</div>

---

## 这个 Skill 能做什么

SigNoz Query Skill 将日志、调用链、字段发现和服务查询整合到一个本地 Skill 中。你描述问题，Agent 选择环境、发现字段、组织查询，再结合日志和 span 给出分析。

> **一次典型调查**：获取 Trace → 定位异常 span → 查询关联日志 → 聚合相同请求 → 整理证据与结论。

```text
你提出问题
    ↓
Agent 读取 Skill，确定环境和查询条件
    ↓
本地 Python CLI → SigNoz HTTP API
    ↓
JSON 结果 → Agent 分析并回答
```

- **按任务加载**：先读 Skill 入口，再读取当前命令的参考说明。
- **直接访问 SigNoz**：通过 HTTP API 查询，无需启动 MCP 服务。
- **多环境管理**：同一安装副本可配置 work、test 等环境。
- **结果便于分析**：保留原始字段、时间窗口、分页状态和后端元信息。
- **文档按需联网**：Agent 搜索官方页面，CLI 获取 Markdown 全文或指定章节。

## 查询能力

| 场景 | 命令 | 返回内容 |
| --- | --- | --- |
| 查错误、关键词和业务日志 | `logs search` | 日志记录及分页信息 |
| 统计日志数量和趋势 | `logs aggregate` | 计数、分组或时间序列 |
| 找慢请求和异常 span | `traces search` | 匹配的 span 或 Trace |
| 分析一个已知 Trace | `traces get` | 最多 1000 个完整 span 及父子层级 |
| 统计耗时和请求分布 | `traces aggregate` | span 计数、分组、延迟分位数 |
| 确认有哪些字段 | `fields keys` | 字段名、上下文和完整性状态 |
| 确认字段的实际取值 | `fields values` | 服务名等字段的观察值 |
| 查看活跃服务 | `services list` | 时间窗口内活跃的 Trace 服务 |
| 阅读官方文档 | `docs fetch` | Markdown 全文、章节、来源与抓取时间 |

## 快速开始

### 1. 安装到 Codex

将下面这句话发给 Codex：

```text
请从 https://github.com/GAATTC0/signoz-query-skill 安装 skill/signoz-query，
并在安装目录创建虚拟环境、安装 requirements.lock，最后运行 doctor 检查。
```

默认安装位置为 `~/.codex/skills/signoz-query`；Windows 对应 `%USERPROFILE%\.codex\skills\signoz-query`。安装完成后，下一轮对话即可使用 `$signoz-query`。

### 2. 提供查询环境

```text
使用 $signoz-query，帮我配置 work 环境。
SigNoz 地址和 API Key 我会提供给你。
```

配置保存在当前安装副本的 `config.json`。有多个环境时，在请求中明确名称即可。

### 3. 开始调查

```text
使用 $signoz-query，分析 work 环境的 Trace：<trace-id>，找出报错根因。
```

```text
使用 $signoz-query，查 test 环境 payment-api 最近 30 分钟的 ERROR 日志，
按错误类型整理，并找出相关 Trace。
```

```text
使用 $signoz-query，统计 work 环境 order-api 最近一小时的慢 span，
按 operation 分组查看数量和 p99。
```

## 运行要求

| 项目 | 要求 |
| --- | --- |
| Python | 3.11–3.14 |
| 直接依赖 | Click 8.1.8、httpx 0.28.1 |
| 网络 | 能访问目标 SigNoz；读取官方文档时能访问 signoz.io |
| 认证 | 目标环境的 SigNoz URL 与具有查询权限的 API Key |
| 分发 | Windows、Linux、macOS 共用源码 ZIP，在各自系统安装依赖 |

完整依赖版本见 [requirements.lock](requirements.lock)。Skill 优先使用安装目录内的 `.venv`，通过解释器绝对路径调用，无需激活虚拟环境。运行时或依赖缺失时，Agent 会先确认安装范围。

## 配置环境

下面的示例在 **PowerShell** 中执行。先设置当前安装目录、Python 和入口路径：

```powershell
$skillRoot = Join-Path $env:USERPROFILE '.codex/skills/signoz-query'
$python = Join-Path $skillRoot '.venv/Scripts/python.exe'
$entry = Join-Path $skillRoot 'scripts/signoz_cli.py'
```

### 创建或更新环境

准备一个保存在仓库外的临时 JSON 文件，例如 `work.config.json`：

```json
{
  "url": "https://signoz.example.com",
  "apiKey": "<你的 API Key>"
}
```

执行配置并检查连接，完成后删除临时文件：

```powershell
& $python $entry config set --env work --input ./work.config.json
& $python $entry config list
& $python $entry config check --env work
Remove-Item -LiteralPath ./work.config.json
```

也支持 `--input -` 从标准输入读取 JSON。更新时可只提供 `url` 或 `apiKey` 中的一项，保留指定环境的其余配置。

### 环境选择规则

| 当前情况 | 行为 |
| --- | --- |
| 显式指定 `--env work` | 使用 work，配置不足时提示补充 |
| 未指定，且只有一个完整环境 | 使用唯一环境 |
| 有多个环境且未指定 | 要求选择，不猜测、不切换环境重试 |
| 配置损坏 | 返回 `CONFIG_INVALID`，保留原文件 |

每个安装副本独立保存配置。`config list` 只显示 URL、Key 是否存在等摘要。`config.json`、虚拟环境和临时凭据文件不会进入发布包；仓库也已忽略本地配置。

## 使用示例

以下命令沿用前面定义的 `$python` 和 `$entry`。Linux/macOS 可直接使用安装目录的 `.venv/bin/python` 执行同一个 `scripts/signoz_cli.py` 入口。

### 从 Trace 开始排查

```powershell
& $python $entry --env work traces get --trace-id '<32 位 Trace ID>'
```

已知 Trace ID 时无需填写时间窗口。结果包含完整 span 和父子层级；达到上限时，`meta.possiblyTruncated` 会标记可能截断。

### 搜索错误日志与慢 span

```powershell
& $python $entry --env work logs search --time-range 30m --service payment-api --severity ERROR --limit 20
& $python $entry --env work traces search --time-range 1h --service payment-api --min-duration 500ms --limit 20
```

### 发现字段和值

```powershell
& $python $entry --env work fields keys --signal logs --field-context resource --search-text service
& $python $entry --env work fields values --signal logs --field-context resource --name service.name --limit 20
& $python $entry --env work services list --time-range 6h
```

### 聚合统计与趋势

```powershell
& $python $entry --env work logs aggregate --time-range 1h --aggregations 'count()' --group-by resource.service.name
& $python $entry --env work traces aggregate --service payment-api --time-range 1h --aggregations 'p99(duration_nano)'
& $python $entry --env work logs aggregate --time-range 1h --aggregations 'count()' --request-type time_series --step-interval 1m
```

`count()` 统计匹配的日志行或 span。统计请求量时，应结合实际字段筛选入口或根 span；不能把所有 span 数量直接当作请求量。

### 使用 JSON 输入与完整结果导出

将复杂条件写入查询文件，例如 `query.input.json`：

```json
{
  "timeRange": "30m",
  "service": "payment-api",
  "severity": "ERROR",
  "limit": 50
}
```

```powershell
& $python $entry --env work logs search --input ./query.input.json --limit 10 --output-file ./logs-result.json
```

显式 CLI 参数覆盖 JSON 输入，因此这里实际使用 `limit=10`。结果完整写入文件，stdout 返回文件路径、元信息和结构摘要。

### 获取官方文档

```powershell
& $python $entry docs fetch --url /docs/logs-management/logs-api/overview/
& $python $entry docs fetch --url /docs/logs-management/logs-api/overview/ --heading '<章节 ID 或标题>'
```

文档获取无需业务配置或 API Key。支持完整 URL、`/docs/` 路径、`.md` 地址和 URL 章节片段。需要找页面时，由 Agent 使用网页搜索定位 `signoz.io/docs/`，再调用 `docs fetch`。

### 查看命令契约与运行环境

```powershell
& $python $entry commands
& $python $entry describe logs.search --json
& $python $entry logs search --help
& $python $entry doctor
& $python $entry version
```

`commands`、`describe`、`doctor`、`version` 仅依赖 Python 标准库，无需 SigNoz 认证。

## 结果与错误

业务查询统一返回：

| 字段 | 含义 |
| --- | --- |
| `data` | 日志、span、聚合结果、字段、服务或文档正文 |
| `meta` | 命令、环境、时间窗口、实际限制、分页和后端元信息 |
| `notes` | 当前结果的解释、单位及完整性提示 |

查询不会自动遍历全部分页。续查时使用首次结果的 `meta.window.start/end` 和 `meta.pagination.nextOffset`；`hasMore=null` 表示后续页状态未知。字段接口的 `complete=false` 和后端实际步长也会保留。

错误以 JSON 写入 stderr，使用稳定错误码和非零退出码：

| 退出码 | 错误类别 | 处理方向 |
| --- | --- | --- |
| 2 | 参数不合法 | 修正参数或查询表达式 |
| 3 | 配置缺失、环境未选、配置损坏 | 补充配置、选择环境或恢复文件 |
| 4 | 认证失败、权限不足 | 检查 API Key 和查询权限 |
| 5 | 依赖缺失、运行时不兼容 | 准备兼容 Python 和依赖 |
| 6 | 网络、上游或不支持的能力 | 根据错误详情处理 |
| 7 | 文档或章节不存在 | 调整 URL，或从可用章节中选择 |
| 1 | 内部异常 | 查看安装目录的 diagnostics.log |

## 安装与更新

### 从源码安装

```powershell
git clone https://github.com/GAATTC0/signoz-query-skill.git
cd signoz-query-skill

py -3 -m venv skill/signoz-query/.venv
$sourcePython = Join-Path $PWD 'skill/signoz-query/.venv/Scripts/python.exe'
& $sourcePython -m pip install -r requirements.lock
& $sourcePython tools/package_skill.py --install-to "$env:USERPROFILE/.codex/skills/signoz-query"
```

在安装副本中建立独立虚拟环境：

```powershell
py -3 -m venv "$env:USERPROFILE/.codex/skills/signoz-query/.venv"
& "$env:USERPROFILE/.codex/skills/signoz-query/.venv/Scripts/python.exe" -m pip install -r "$env:USERPROFILE/.codex/skills/signoz-query/requirements.lock"
& "$env:USERPROFILE/.codex/skills/signoz-query/.venv/Scripts/python.exe" "$env:USERPROFILE/.codex/skills/signoz-query/scripts/signoz_cli.py" doctor
```

`py -3` 需要指向受支持的 Python 版本；也可以替换为本机解释器绝对路径。

### 生成 ZIP

```powershell
& $sourcePython tools/package_skill.py
```

生成 `dist/signoz-query-<版本>.zip`，解压后的顶层目录为 `signoz-query/`。包内包含 Skill 入口、源码、命令元信息、参考说明、依赖锁文件和 LICENSE。

### 更新已有安装

```powershell
git pull --ff-only
& $sourcePython tools/package_skill.py --install-to "$env:USERPROFILE/.codex/skills/signoz-query"
```

更新保留已有 `config.json` 和 `.venv`，并清理已退役的文档资源。锁文件变化后，在安装副本重新执行 `pip install -r requirements.lock`，再运行 `doctor`。

## 开发维护

```text
signoz-query-skill/
├── README.md
├── LICENSE
├── requirements.lock                 运行依赖的唯一维护来源
├── docs/                             架构设计与实施记录
├── skill/signoz-query/
│   ├── SKILL.md                       Agent 入口与任务路由
│   ├── scripts/signoz_cli.py          命令入口
│   ├── scripts/signoz_cli/            Python 实现与版本定义
│   ├── metadata/                     命令契约与索引
│   ├── references/                   按命令拆分的使用说明
│   ├── requirements.lock             打包时同步
│   └── LICENSE                       打包时同步
└── tools/
    ├── generate_references.py         生成 schema、索引和参考参数表
    ├── package_skill.py               打包与安装更新
    └── reference-notes/               人工维护的查询指引
```

参数定义只维护在 `metadata/tools/*.json`，查询指引维护在 `tools/reference-notes/`。修改后执行：

```powershell
& $sourcePython tools/generate_references.py
& $sourcePython tools/package_skill.py
```

版本号统一维护在 `skill/signoz-query/scripts/signoz_cli/__init__.py`。详细设计见 [架构设计](docs/architecture-design.md)，功能验收记录见 [实施记录](docs/implementation.md)。

## 兼容范围

当前接口以 **SigNoz v0.131.0** 为目标，覆盖普通日志与 Trace 查询、字段发现、服务列表和官方文档获取。`builder_ai_query` 返回明确的不支持错误。官方文档持续更新，其中描述的能力需结合实际后端版本判断。

## 许可与来源

本项目使用 [Apache License 2.0](LICENSE)。查询协议和行为参考 [SigNoz MCP Server](https://github.com/SigNoz/signoz-mcp-server)，参考提交及 Python 改写说明保留在 LICENSE 中。官方文档按需从 [signoz.io/docs](https://signoz.io/docs/) 获取，正文权利归原权利人所有。
