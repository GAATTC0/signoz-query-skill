# SigNoz Query Skill 架构设计

## 1. 方案与目标

采用 Agent → Skill 内的 Python CLI → SigNoz HTTP API 的调用方式，将 8 个 SigNoz 查询工具和官方文档获取迁移为 9 个命令。官方文档搜索由 Agent 的网页搜索完成。

核心决策：

- 一套 Python 源码和依赖声明跨 Windows、Linux、macOS 分发，各执行环境使用本机兼容的 Python。
- 保留 SKILL.md 主入口，references 按工具拆分，Agent 只读取当前任务需要的说明。
- 环境 URL 和 API Key 保存到已安装 skill 的 config/config.json，支持 test、work 等多组环境。
- 缺少配置时向用户索取并保存；多环境无法判断时向用户确认后再查询。
- Python 缺失、版本不兼容或依赖缺失时，先向用户确认，再安装必要组件。
- CLI 直接请求 SigNoz；不启动 MCP 进程，不部署 HTTP MCP，不要求修改 hihidata-deploy。

初始目标后端为用户现有的 SigNoz v0.131.0。功能边界以当前选定的 9 个命令为准；接口与参数兼容性作为实现验收内容。

本文是后续实现契约。命令、路径和 JSON 示例描述计划交付的行为。

## 2. 能力范围

### 2.1. 业务命令

| MCP 工具 | CLI 命令 | 用途 |
| --- | --- | --- |
| signoz_search_logs | logs search | 搜索日志记录 |
| signoz_aggregate_logs | logs aggregate | 日志计数、聚合和趋势 |
| signoz_search_traces | traces search | 搜索 span、发现 Trace ID |
| signoz_get_trace_details | traces get | 查询单个 Trace 的 spans 和层级 |
| signoz_aggregate_traces | traces aggregate | Trace 聚合、分组和延迟统计 |
| signoz_get_field_keys | fields keys | 发现查询字段 |
| signoz_get_field_values | fields values | 发现字段值 |
| signoz_list_services | services list | 查询时间窗口内活跃的 Trace 服务 |
| signoz_fetch_doc | docs fetch | 联网获取官方 Markdown 正文或指定章节 |

不增加指标查询、异常管理、告警、仪表板或任意 API 透传命令。字段工具原有的 signal 等参数保留，以免仅因 CLI 化改变工具语义；基础工作流优先使用 logs、traces。

### 2.2. 本地辅助命令

| 命令 | 行为 |
| --- | --- |
| commands | 返回 9 个业务命令的 ID、名称和一句话用途 |
| describe <command-id> | 查看单个命令的参数、输入输出和示例 |
| describe <command-id> --json | 返回单个命令的结构化元信息 |
| config list | 列出环境名、URL 和配置完整状态，不输出 Key |
| config set --env <name> --input - | 从标准输入接收 URL、Key，创建或更新环境 |
| config check --env <name> | 检查选定环境的配置与实际 API 访问 |
| doctor | 检查 Python 和运行依赖，不自动安装 |
| version | 返回 CLI 版本和元信息版本 |

配置命令仅操作本机文件。业务命令仅执行查询。CLI 不内置交互式环境选择或安装向导，避免 Agent 调用时阻塞在终端提示上。

## 3. 总体架构

```mermaid
flowchart TD
    A[Agent 接收用户任务] --> B[读取 SKILL.md]
    B --> C{Python 与依赖可用}
    C -- 否 --> D[向用户确认安装]
    D -- 同意 --> E[安装必要组件并重新检查]
    E --> C
    C -- 是 --> F[读取单个命令 reference 或 describe]
    F --> G{命令需要业务环境}
    G -- 是 --> H[检查配置并确定环境]
    H --> I{配置缺失或环境不明确}
    I -- 是 --> J[询问用户并保存配置或确认环境]
    J --> H
    I -- 否 --> K[执行 Python CLI]
    G -- 否 --> K
    K --> L[参数归一化与命令分发]
    L --> M[HTTP 客户端与查询构造]
    M --> N[SigNoz HTTP API]
    L --> O[官方 Markdown HTTP 获取]
    N --> P[JSON 结果与退出码]
    O --> P
    P --> Q[Agent 分析并回答]
```

职责分工：

| 层次 | 职责 |
| --- | --- |
| Agent / Skill | 理解意图、询问环境和配置、取得安装确认、选择说明与命令 |
| CLI | 解析参数、选择显式环境、执行查询、管理本地配置、输出稳定结果 |
| 查询模块 | 时间换算、过滤表达式组合、Query Builder v5 请求构造 |
| HTTP 客户端 | URL 拼接、认证、超时、状态码和响应处理 |
| 文档模块 | 联网获取官方 Markdown，提取正文和章节 |

缺少环境或依赖时，CLI 返回可识别的状态；提问发生在 Agent 对话中。用户拒绝安装时停止依赖该组件的后续操作，不自动切换到 MCP 或别的后端。

## 4. Python 分发与项目结构

### 4.1. 技术选择

| 组件 | 选择 |
| --- | --- |
| Python | 3.11 及以上；实现中维护明确支持版本范围 |
| CLI 框架 | Click，提供命令组、选项和帮助 |
| HTTP | httpx，同步请求；共享认证、超时和响应处理 |
| 配置、schema、结果序列化 | 标准库 json |
| 文档获取 | httpx 获取官方 Markdown，Agent 使用网页搜索定位页面 |
| 路径与时间 | pathlib、datetime、zoneinfo 等标准库 |
| 用户运行方式 | Python 执行 skill 内 scripts/signoz_cli.py |
| 依赖锁定 | requirements.lock，发布时固定经过验证的版本 |

不引入 MCP SDK、Go 运行时、常驻进程或 CLI-Anything 运行依赖。默认不做 REPL。

### 4.2. 源码目录

```text
signoz-query-skill/
├── docs/
│   └── architecture-design.md
├── pyproject.toml
├── requirements.lock
├── skill/
│   └── signoz-query/
│       ├── SKILL.md
│       ├── scripts/
│       │   ├── signoz_cli.py
│       │   └── signoz_cli/
│       │       ├── cli.py
│       │       ├── catalog.py
│       │       ├── config.py
│       │       ├── client.py
│       │       ├── errors.py
│       │       ├── output.py
│       │       ├── querybuilder/
│       │       │   ├── time_window.py
│       │       │   ├── filters.py
│       │       │   ├── search.py
│       │       │   └── aggregate.py
│       │       └── commands/
│       │           ├── logs.py
│       │           ├── traces.py
│       │           ├── fields.py
│       │           ├── services.py
│       │           └── docs.py
│       ├── metadata/
│       │   ├── index.json
│       │   └── tools/                 每个业务命令一份 JSON 定义
│       ├── config/config.json         默认假配置
│       ├── references/                每个工具一份使用说明
│       └── requirements.lock
├── tools/
│   ├── generate_references.py
│   └── package_skill.py
└── dist/                              发布脚本生成
```

Skill 附带 config/config.json 假配置，安装后由本机维护实际环境；.venv 按需创建。发布包始终生成假配置，不复制本机凭据或虚拟环境。发布时将根目录 requirements.lock 复制进 skill，保持单一依赖来源。

代码从 scripts/signoz_cli.py 的真实路径定位 skill 根目录，不依赖当前工作目录。命令模块延迟加载，查询日志时不加载文档检索资源。

### 4.3. 跨平台交付

分发一个包含纯 Python 源码、元信息和参考文档的 ZIP 包。Windows、Linux、macOS 共用同一份包，不包含按平台选择的原生可执行文件。

各平台使用本机 Python 和安装到本机的依赖；依赖安装器按平台选择所需依赖包。虚拟环境不随 ZIP 分发，也不跨平台复制。

路径处理使用 pathlib，不依赖 Bash、PowerShell 专用语法、Linux 命令或写死的盘符。只有初始化时选择 Python 解释器的操作由 Agent 按实际系统完成。

## 5. 环境配置与持久化

### 5.1. 配置位置与结构

配置只读取当前安装副本的 config/config.json：

```text
<installed-skill>/signoz-query/config/config.json
```

实际配置的结构：

```json
{
  "schemaVersion": 1,
  "environments": {
    "test": {
      "url": "https://signoz.example.com",
      "apiKey": "<用户提供的 test Key>"
    },
    "work": {
      "url": "https://signoz-work.example.com",
      "apiKey": "<用户提供的 work Key>"
    }
  }
}
```

默认文件提供 example 假配置，首次使用时替换或补充实际环境；假配置返回 CONFIG_REQUIRED。URL 和 Key 都持久化到该文件。配置文件不使用环境变量引用代替 Key。首版不设置隐式默认环境；环境选择规则见下一节。

### 5.2. 缺失配置与更新流程

1. Agent 调用 config list，读取环境名、URL 和 hasApiKey 等摘要，不全文读取带 Key 的配置文件。
2. 没有配置文件或没有任何环境时，询问用户环境名称、URL 和 API Key。
3. 指定环境不存在或缺少字段时，仅询问缺少的信息；不复制其他环境的 Key。
4. 用户提供后，Agent 通过 config set 保存，CLI 仅更新指定环境，保留其他环境。
5. CLI 返回不含 Key 的写入结果；Agent 读取摘要确认保存成功，再执行所需查询。
6. 用户明确要求替换已有 URL 或 Key 时，执行更新；已确定的目标环境无需重复询问。

用户回复不完整时继续询问缺少部分。保存配置不等于连接成功；查询失败时根据返回错误继续处理。

配置写入采用同目录临时文件加原子替换，避免中途退出产生半份 JSON。配置 JSON 损坏时返回 CONFIG_INVALID，向用户确认恢复方式，不自动覆盖已有内容。

### 5.3. 环境选择规则

| 情况 | 行为 |
| --- | --- |
| 用户明确指定 test、work 等环境 | 使用指定环境；缺配置则询问并保存 |
| 当前调查中已由用户确认环境，任务没有切换迹象 | 沿用该环境，调用时仍显式传 --env |
| 只有一组完整配置，用户没有指定环境 | 使用唯一环境，并在结果摘要中标明环境 |
| 多组环境且当前任务没有明确目标 | 向用户列出环境名，询问本次使用哪个 |
| 用户的环境名称有多个匹配或语义不明确 | 向用户确认，未确认前不查询 |
| 用户指定的环境配置不完整 | 索取该环境缺失的 URL 或 Key，不退回其他环境 |

不得根据配置顺序、上一次进程使用的环境、日志服务名或域名相似度自动选择。环境选择只在当前已确认的调查上下文中沿用，不跨新任务默认为上次环境。

CLI 在多环境且未传 --env 时返回 ENVIRONMENT_REQUIRED，并附带可选环境名。CLI 不自己向终端读取选择。

docs、commands、describe、version、doctor 无需业务环境，不因 test/work 不明确而阻塞。

### 5.4. Key 的读写边界

- Key 仅在配置文件和发往所选 SigNoz 的 SIGNOZ-API-KEY 请求头中使用。
- config list、普通输出、错误、调试日志和 describe 均不回显 Key。
- config set 从 stdin 或本机输入文件接收 URL、Key，不将 Key 放进命令行选项。
- 发布包、版本控制和示例配置中不包含真实配置；.gitignore 忽略本地配置、.venv 和临时凭据文件，仅允许提交 skill/signoz-query/config/config.json 假配置；打包从固定模板生成该文件。
- 更新 skill 时保留安装目录的 config/config.json 和本机 .venv，新路径不存在时迁移旧版根目录配置；依赖锁变化后执行检查，缺依赖时重新取得安装确认。

## 6. Python 和依赖引导

SKILL.md 必须明确以下执行规则：

1. 先识别实际系统和可用解释器。优先使用 skill 本地 .venv；否则检查系统 Python、Windows py、python3 或 python，确认版本与实际可执行路径。
2. 不把命令存在等同于 Python 可用；Windows 商店占位命令等情况以实际版本检查结果为准。
3. 找不到兼容 Python 时，向用户说明需要的 Python 版本与拟采用的安装方式，取得确认后再安装；不默认安装包管理器或修改系统配置。
4. 对选定解释器运行依赖检查。存在兼容运行环境且依赖齐全时直接使用，不重复创建虚拟环境。
5. 缺 Click、httpx 等依赖时，列出需要安装的组件，询问是否在 skill 目录下建立 .venv 并安装锁定依赖。
6. 获得确认后，仅执行已说明范围的安装，随后重新检查；同一安装操作无需再次询问。安装方式或范围发生实质变化时重新确认。
7. 用户拒绝安装时，说明当前缺少的运行条件，并停止依赖该条件的调用。

推荐安装命令形态，具体解释器路径由实际环境确定：

```text
<python> -m venv <skill-root>/.venv
<venv-python> -m pip install -r <skill-root>/requirements.lock
<venv-python> <skill-root>/scripts/signoz_cli.py doctor
```

虚拟环境解释器：Windows 为 .venv/Scripts/python.exe，Linux/macOS 为 .venv/bin/python。直接使用该解释器，无需 activate，也无需全局 pip install。

doctor 使用标准库执行基础检查，不能因为顶层导入缺失依赖而自身无法报告缺少什么。文档获取使用同一套 httpx 依赖，无需数据库或 FTS5。

运行中发现 ImportError 时返回依赖缺失信息，由 Agent 发起上述流程。CLI 永远不自行下载 Python、安装依赖或修改 PATH。

## 7. 命令输入与元信息

### 7.1. 调用方式

命令文档中的 signoz 是命令简称。skill 的实际调用始终使用已选定解释器和入口文件的绝对路径：

```text
<python> <skill-root>/scripts/signoz_cli.py --env test logs search --time-range 30m --limit 20
<python> <skill-root>/scripts/signoz_cli.py --env work traces get --trace-id <trace-id>
<python> <skill-root>/scripts/signoz_cli.py --env test logs search --input query.json
```

JSON 输入保留 MCP 参数名；命令行使用短横线选项：

```json
{
  "timeRange": "30m",
  "filter": "severity_text = 'ERROR'",
  "limit": 20,
  "selectFields": ["body", "service.name", "trace_id"]
}
```

- --input <path> 读取 JSON 文件，--input - 读取标准输入。
- 只有用户显式传入的命令行参数覆盖 JSON 文件，解析器默认值不能提前覆盖文件值。
- 合并输入后再填充默认值、转换类型和校验必要字段。
- 支持 false、0 等显式值，不使用真假判断代替“是否提供”。
- 不要求 searchContext；查询不重复携带用户完整原始请求。
- 不提供含 Key 的全局命令行参数，也不通过输入 JSON 覆盖环境认证。

### 7.2. 元信息来源

metadata/tools 每个命令一份定义，作为发布包的唯一命令契约来源：

```json
{
  "schemaVersion": 1,
  "id": "logs.search",
  "mcpTool": "signoz_search_logs",
  "command": ["logs", "search"],
  "summary": "搜索日志记录",
  "requiresEnvironment": true,
  "readOnly": true,
  "parameters": [
    {
      "name": "timeRange",
      "flag": "--time-range",
      "type": "string",
      "required": false,
      "default": "1h",
      "description": "相对时间窗口，例如 30m、1h、7d"
    }
  ],
  "examples": [],
  "inputSchema": {},
  "outputSchema": {},
  "reference": "references/logs-search.md"
}
```

parameters 是参数名、默认值、范围和描述的唯一维护位置；inputSchema、CLI 选项和参数表据此生成。outputSchema 独立描述统一输出与命令数据，不把示例中的空对象当成最终契约。

index.json 仅存命令 ID、摘要和单项文件路径。commands 不加载全部详细定义；describe 只读取目标命令定义。参数合并、字段命名转换和执行分发共用该目录，不另外维护一套手写参数表。

references 由元信息生成参数表和示例，维护的调查指引从独立模板合并，不覆盖人工说明。发布时记录 MCP 参考提交、CLI 版本和元信息版本。

## 8. SigNoz API 与查询迁移

### 8.1. 迁移来源

参考仓库：F:/[PROJECTS]/signoz-mcp-server。

参考提交：21605bc87b077282c74914a4349713ae5f0632d2；当前工作区 register.go 和 schema_compat.go 还包含本次固定开放 10 个工具的修改。

| 现有实现 | Python 迁移内容 |
| --- | --- |
| internal/handler/tools/logs.go、logs_helper.go | 日志参数、过滤组合、搜索和聚合语义 |
| internal/handler/tools/traces.go、traces_helper.go | span 搜索、Trace 获取、聚合和返回处理 |
| internal/handler/tools/fields.go | 字段上下文、字段值查询、complete 状态 |
| internal/handler/tools/services.go | 服务查询、稳定排序、分页和单位 |
| pkg/querybuilder/request.go | Query Builder v5 JSON 结构 |
| pkg/timeutil 与相关参数解析 | 时间窗口、单位和明确起止时间 |
| internal/client/client.go | 路由、请求方法、认证、错误处理 |
| internal/handler/tools/results.go 等 | 结果、分页、截断、必要提示 |
| internal/docs | 文档 URL 归一化和章节选择 |

Python 版本迁移的是行为和请求契约，不直接导入 Go 包。原 MCP 仓库保持现有代码，不为 CLI 抽取 Go 共享层，也不要求用户运行 Go 导出器。

### 8.2. HTTP 路由

| 命令 | 请求 |
| --- | --- |
| logs search / logs aggregate | POST /api/v5/query_range |
| traces search / traces aggregate | POST /api/v5/query_range |
| traces get | 用 trace_id 构造 spans 查询，POST /api/v5/query_range |
| fields keys | GET /api/v1/fields/keys |
| fields values | GET /api/v1/fields/values |
| services list | POST /api/v2/services |
| docs fetch | GET https://signoz.io/docs/<page>.md，不访问业务环境 |

字段工具原有 AI 分支等能力在迁移清单中逐项标记；v0.131.0 不支持的特性返回明确的不支持信息，不要求升级才能使用基础日志、普通 Trace 查询。

HTTP 客户端使用所选环境的 URL 和 SIGNOZ-API-KEY。保留用户配置的基础路径，不使用会丢弃路径前缀的 URL 拼接方式。默认校验证书，并设置有限请求超时。

config check 不以较新版本的 Service Account 身份接口为唯一门槛，选择基础查询所需的轻量 API 检查认证。配置摘要与连接检查分开，正常查询不额外重复做身份预检。

### 8.3. 关键语义

- 查询时间窗口统一在 Python 中计算，再转换为对应接口需要的单位。不能把 query_range 的毫秒直接传给采用纳秒字符串的服务接口。
- start 与 end 成对提供时优先于 timeRange；分页续查固定使用首次解析出的起止时间，避免相对时间持续漂移。
- 日志与 Trace 过滤使用各自支持的语法；service 等快捷参数与显式 filter 用括号和 AND 组合。
- 字段和观察值按当前环境发现，不把 test 查询到的字段值直接当作 work 已存在。
- 字段发现命令没有时间范围，不能声称返回值仅来自本次日志时间窗口。
- traces search 默认返回 spans；traces get 根据已知 ID 查询 spans 并组织层级，不把一页结果声称为无限完整的 Trace。
- services list 表示时间窗口内活跃的 Trace 服务；缺少服务不等于日志中不存在对应 service.name。
- 明确保留纳秒时长、百分比和速率的单位，返回实际应用的限制和必要的查询提示。
- 后端返回缺字段、接口不支持或参数错误时，给出可行动错误；不静默丢弃条件后再请求其他环境。

## 9. 输出、分页与错误

业务命令默认 stdout 输出一份 JSON；运行日志写 stderr，日志文本使用英文。命令说明和 skill 使用中文。

成功结果示例：

```json
{
  "data": [],
  "meta": {
    "command": "logs.search",
    "environment": "test",
    "window": {"start": 0, "end": 0, "unit": "ms"},
    "limit": 20,
    "offset": 0,
    "returned": 0,
    "pagination": {"hasMore": false, "nextOffset": null}
  },
  "notes": []
}
```

window 在此仅为结构示例。实际结果填程序计算的时间，不输出占位值。data 按命令 schema 使用数组或对象。

规则：

- 不同时输出 MCP content 与 structuredContent，避免同一结果重复。
- 不自动遍历所有分页；结果不足时由 Agent 决定是否续查。
- 无法确认后续页时 hasMore 为 null，不伪造 total 或断言已经完整。
- 支持现有工具的条数限制、返回字段和文档章节选择。
- Trace spans 达到上限、后端调整步长或字段列表不完整时，在 notes / meta 中表达实际状态。
- 对大结果支持 --output-file，将完整结果写入用户指定文件，stdout 返回行数、摘要和文件路径。
- 保留后端返回的可用跳转链接；不为老版本编造深链接。

错误 JSON 使用统一结构：

```json
{
  "error": {
    "code": "ENVIRONMENT_REQUIRED",
    "message": "请选择本次查询环境",
    "details": {"environments": ["test", "work"]}
  }
}
```

普通 CLI 失败时 stdout 为空，stderr 输出上述 JSON，并使用非零退出码。Agent 解析 stderr 后执行提问或纠正输入，不依赖匹配整段自然语言。

| 退出码 | 典型错误码 | Agent 行为 |
| --- | --- | --- |
| 0 | 无 | 分析结果 |
| 2 | INVALID_ARGUMENT | 修正参数或向用户确认缺失信息 |
| 3 | CONFIG_REQUIRED、ENVIRONMENT_REQUIRED、CONFIG_INVALID | 询问配置、环境或恢复方式 |
| 4 | AUTHENTICATION_FAILED、PERMISSION_DENIED | 询问是否更新 Key，或说明权限不足 |
| 5 | DEPENDENCY_MISSING、RUNTIME_UNSUPPORTED | 先确认，再安装必要组件 |
| 6 | NETWORK_ERROR、UPSTREAM_ERROR、UNSUPPORTED_FEATURE | 根据原因处理，不切换环境重试 |
| 7 | DOC_NOT_FOUND、HEADING_NOT_FOUND | 调整搜索、URL 或章节 |
| 1 | INTERNAL_ERROR | 返回简洁错误，保留本机诊断信息 |

Python 本身无法启动时没有 CLI 退出码，由 Agent 的运行环境检查流程接管。

## 10. 文档命令实现

文档按需联网获取，发布包不包含文档正文或全文索引：

1. Agent 使用网页搜索定位 signoz.io/docs/ 官方页面；使用内置浏览器时打开 Bing 搜索结果页。
2. docs fetch 将官方 URL 或 /docs/ 路径归一化为页面地址，请求对应 .md Markdown。
3. 返回全文或指定章节，同时返回可用章节、实际来源 sourceUrl 和抓取时间 fetchedAt。
4. 文档获取不读取 SigNoz 业务配置，不发送 API Key，不保存本地快照。
5. 网络失败、页面不存在、站点异常分别返回 NETWORK_ERROR、DOC_NOT_FOUND、UPSTREAM_ERROR。

联网文档来源与查询方式由命令实现和使用指引维护。官方文档持续更新，Agent 结合目标 SigNoz 版本判断功能适用性。

## 11. Skill 入口与按需阅读

### 11.1. SKILL.md 内容

主入口保留以下内容：

- name、description，明确适用于 SigNoz 日志、普通 Trace、字段、服务和官方文档查询。
- 根据真实运行环境选择 Python 的规则；缺 Python 或依赖必须先取得用户安装确认。
- config/config.json 的固定位置、默认假配置、缺配置时询问和保存更新的流程。
- 多环境不明确必须询问，已确认环境的沿用规则。
- 9 个命令的简短索引与对应 reference 路径。
- 调用绝对入口路径、使用 --env、读取 JSON 错误的约定。
- 简短的字段发现 → 查询 → 按需关联 Trace 的调查流程。

入口不包含全部参数、schema、完整输出示例或长篇语法说明。skill 的简短发现元信息会由支持它的 Agent 加载，不能宣称上下文成本为零。

### 11.2. references 布局

```text
references/
├── logs-search.md
├── logs-aggregate.md
├── traces-search.md
├── traces-get.md
├── traces-aggregate.md
├── fields-keys.md
├── fields-values.md
├── services-list.md
├── docs-fetch.md
├── query-syntax.md
└── setup.md
```

前 9 个文件分别对应 9 个命令。每份说明包含用途、参数、默认值、单位、调用示例、分页和结果要点。query-syntax.md 仅在复杂过滤或聚合时读取；setup.md 仅在解释器、依赖或配置需要处理时读取。

Agent 读取某个 reference 后无需再次调用 describe 取得同样信息。describe 是命令自发现与缺少文档时的补充入口，避免一次查询重复读取两套相同说明。

## 12. 发布、更新与来源记录

- 交付源码与通用 skill ZIP，支持将同一包安装到不同 Agent 认可的 skill 目录。
- 每个安装副本拥有独立 config/config.json；不自动同步不同 Agent 目录中的凭据。
- 安装和更新工具保留现有 config/config.json 和 .venv，按需迁移旧版根目录配置，移除退役的文档数据库、搜索元信息与对应参考。
- 更新不自动安装缺失依赖，仍遵循用户确认流程。
- 发布包不包含 .venv、缓存、真实 Key、本机绝对路径或 Go MCP 二进制。
- CLI 版本与元信息版本统一维护在 scripts/signoz_cli/__init__.py，版本命令和打包脚本使用同一来源。
- LICENSE 保留参考仓库、提交、作者、许可和改写说明。
- 迁移源码与文档内容时保留各自适用的许可证及来源说明。

## 13. 实施阶段与验收

| 阶段 | 实现内容 | 完成标准 |
| --- | --- | --- |
| 第一阶段 | Python 工程、元信息、入口、JSON 输出、配置存储 | commands / describe 可用，配置支持多环境并保护 Key 输出 |
| 第二阶段 | SKILL.md、setup 引导、按需文档生成 | 缺运行时和依赖先询问，多环境不明确先询问 |
| 第三阶段 | 8 个 SigNoz 业务查询命令 | 请求方法、路径、时间单位和查询语义与参考实现一致 |
| 第四阶段 | 联网文档获取与 Agent 搜索指引 | 无业务认证也可获取文档及章节 |
| 第五阶段 | 发布打包与实际环境验收 | 同一包在目标系统运行，v0.131.0 的日常查询通过 |

具体验收场景：

1. 首次使用缺 Python、缺依赖时，Agent 向用户询问；拒绝后不会安装。
2. 无配置时询问并保存环境；第二次调用直接读取已有配置。
3. test、work 同时存在且用户未指定时先提问；明确选择后整次调查保持同一环境。
4. 更新 work Key 后 test 配置保持原值，摘要和错误中均不显示 Key。
5. 在不同工作目录、带空格和方括号的路径下调用成功。
6. 日志搜索、日志聚合、Trace 搜索、Trace 详情、Trace 聚合、字段名、字段值、服务列表分别验证。
7. 分页固定时间窗口；已知完整、未知后续、实际截断三种状态表达正确。
8. 错误 Key、权限不足、无效过滤条件和网络失败有明确分类，不自动改查其他环境。
9. Agent 仅读取本次所需 reference，不加载全部工具 schema，不使用 MCP 调用。
10. 同一发布包在 Windows、Linux、macOS 使用各自 Python 执行；本机 .venv 不随包分发。
11. 文档获取延迟加载，无业务环境也可联网读取；网页搜索定位页面，fetch 获取全文与章节。

默认不新增单元测试。构建、依赖安装和运行验证在实施时按用户明确授权执行；验证优先覆盖以上可观察行为，不生成只复述实现的测试。

## 14. 技术参考

- MCP 源码：https://github.com/SigNoz/signoz-mcp-server
- Logs API：https://signoz.io/docs/logs-management/logs-api/overview/
- Traces API：https://signoz.io/docs/apm-and-distributed-tracing/traces-api/
- CLI-Anything：https://github.com/HKUDS/CLI-Anything
- CLI-Anything 方法参考：https://github.com/HKUDS/CLI-Anything/blob/main/cli-anything-plugin/HARNESS.md

CLI-Anything 仅用于命令与 skill 组织方式的参考。此方案采用独立 Python HTTP 客户端，发布与执行均不依赖 CLI-Anything 或 MCP 进程。
