# agent frontmatter 字段全表

pier 只认 `scripts/pier_agents.py` 里 `MAPPED_FIELDS` + `META_FIELDS` 列出的字段：
**14 个真正影响 Pi 调用**，1 个只做展示（`description`），**其余全部忽略**。

写不写、写空、写错，三种结果完全不同。下面先给一张总表（每行是一种"情况"），
再给完整文件示例和解析规则。

约定：

- "不写" = 该 key 完全不存在；"写空" = 写了 key 但没有值（`tools:`）或空列表（`tools: []`）。
- "生成参数" 指 pier 拼进 `pi` argv 的部分；`--print`、`--name`、report contract、
  `--session-dir` / `--session-id` 等公共参数不重复列出。
- 用 `pier run --agent-file x.md "task" --dry-run` 可以逐字看到 argv。

## 1. 总表

| 字段 | 情况 | 写法 | 生成的 Pi 参数 | 说明 / 坑 |
|---|---|---|---|---|
| `name` | 不写 | （无） | `--name sql-reviewer` | 用文件名去扩展名的 stem |
| `name` | 写 | `name: sql-reviewer` | `--name sql-reviewer` | 与文件名不一致时 **name 赢**；也是 `pier run` 的查找键 |
| `name` | 写错 | `name: SQL Reviewer` | 参数照发 | `validate` 报 `invalid name`；规则 `^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$`（不支持空格/中文） |
| `name` | 同名冲突 | — | — | 查找优先级：`<cwd>/.pier/agents` > `$PIER_HOME/agents` > 内置 `agents/`；同一层内同名后者覆盖前者 |
| `description` | 建议写 | `description: Reviews SQL migrations. Read-only.` | 无 | 只给 `pier agents list` 看；一句话说清"做什么 + 边界" |
| `description` | 不写 | （无） | 无 | `validate` 只给 warning，不阻断 |
| `model` | 不写 | （无） | 无 `--model` | 用 Pi 自己的默认模型 |
| `model` | 写完整 id | `model: anthropic/claude-sonnet-4-5` | `--model anthropic/claude-sonnet-4-5` | 原样透传，pier 不校验 model id 是否存在 |
| `model` | 带思考级别 | `model: anthropic/claude-sonnet-4-5:low` | `--model ...:low` | **`:level` 后缀优先**，此时 `thinking` 整条被忽略 |
| `model` | 继承 | `model: inherit`（大小写不敏感） | 无 `--model` | 等价于不写；`inherit` 后 `defaultProvider` 也不再生效 |
| `model` | 写空 | `model:` | 无 `--model` | 等价于不写 |
| `model` | 命令行覆盖 | `pier run a "t" --model x/y:high` | `--model x/y:high` | `--model` 赢过文件里的 `model`；`thinking` 是否被抑制按**覆盖后**的值判断 |
| `thinking` | 不写 | （无） | 无 `--thinking` | 用 Pi 默认 |
| `thinking` | 写级别 | `thinking: medium` | `--thinking medium` | 合法值：`off` `minimal` `low` `medium` `high` `xhigh` `max` |
| `thinking` | 关掉 | `thinking: false` | `--thinking off` | `false` 被映射成 `off`（`off` 写法等价，更清楚） |
| `thinking` | 非法值 | `thinking: turbo` | `--thinking turbo`（原样） | **运行时不做校验**，直接交给 Pi 出错；`validate` 会报错 |
| `thinking` | 大写 | `thinking: High` | `--thinking High` | `validate` 通过（比较时 lower），但 argv 是原样；**一律写小写** |
| `thinking` | 被 model 压制 | `model: p/m:low` + `thinking: high` | 无 `--thinking` | 模型前缀级别赢 |
| `defaultProvider` | 不写 | （无） | 无 `--provider` | |
| `defaultProvider` | 写 + model 无前缀 | `model: claude-sonnet-4-5` + `defaultProvider: anthropic` | `--provider anthropic --model claude-sonnet-4-5` | 只补 provider 那一段 |
| `defaultProvider` | model 已带前缀 | `model: openai/gpt-5` + `defaultProvider: anthropic` | 无 `--provider` | 静默忽略，不报错 |
| `defaultProvider` | 没有 model | `defaultProvider: anthropic` | 无 | 静默忽略；`validate` 给 warning `defaultProvider has no effect without model` |
| `tools` | 不写 | （无） | 无 `--tools` | Pi 默认工具集 + Pi 自己的 MCP 规则；pier **从不**加 `--no-mcp` |
| `tools` | 写列表 | `tools: read, grep, find, ls` | `--tools read,grep,find,ls` | 原样透传。名字是白名单，但 MCP 工具不受影响：codemode 脚本仍能间接调全部 server |
| `tools` | 点名 MCP | `tools: read, mcp__radius__*` | `--tools read,mcp__radius__*` | 只要有一条以 `mcp__` 开头，Pi 就把 MCP 工具收窄到匹配项；可用 `mcp__<server>__*` 通配 |
| `tools` | 写空 | `tools:` 或 `tools: []` | `--no-tools` | 模型没有任何工具；MCP server 照旧连接（`--no-tools` 只关工具，不关连接） |
| `tools` | 混入扩展名/未知名 | `tools: read, subagent` | `--tools read,subagent` | 不过滤：`subagent` 在 pi-subagents 加载时是真实工具名，匹配不到的名字由 Pi 静默忽略。`validate` 只对 `mcp:`、含 `/`、以 `.ts`/`.js`/`.mjs`/`.cjs` 结尾的条目给 warning |
| `tools` | 三种写法等价 | `a, b` / `[a, b]` / `- a` 换行 `- b` | 同 `--tools a,b` | 见 §3 解析规则 |
| `excludeTools` | 关掉 MCP 工具 | `excludeTools: mcp__*` | `--exclude-tools mcp__*` | 现在**唯一**不让模型接触 MCP 工具的写法；想连 server 都不连，frontmatter 没有入口 |
| `excludeTools` | 不写或写空 | （无）/ `excludeTools:` | 无 | **和 `tools` 不同**：空的黑名单不产生任何参数 |
| `excludeTools` | 写 | `excludeTools: write, edit` | `--exclude-tools write,edit` | 排在 `--tools` 之后 |
| `excludeTools` | 与 tools 同用 | `tools: read, grep, bash` + `excludeTools: write, edit` | 先白名单再黑名单 | 黑名单只能减，不能加；纯只读用 `tools` 更彻底 |
| `systemPromptMode` | 不写 | （无） | `--system-prompt <body>` | 默认 `replace`：body 顶替 Pi 的系统提示 |
| `systemPromptMode` | 显式 replace | `systemPromptMode: replace` | `--system-prompt <body>` | 同上 |
| `systemPromptMode` | append | `systemPromptMode: append` | `--append-system-prompt <body>` | body 追加在 Pi 系统提示后（内置示例 agents 都用这个） |
| `systemPromptMode` | 写错 | `systemPromptMode: merge` | 按 `replace` 处理 | 运行时**静默回退**；`validate` 报错 |
| `skills` | 不写 | （无） | 无 `--skill` | 不干预：Pi 按自己的规则发现技能 |
| `skills` | 按名字 | `skills: pier, ego-browser` | `--skill <解析出的绝对路径>` ×N | 搜索顺序：`<cwd>/.pi/skills`、`<cwd>/.agents/skills`、`~/.pi/agent/skills`、`~/.agents/skills`；每处依次试 `<name>/SKILL.md`、`<name>/` 目录、`<name>.md` |
| `skills` | 写空 | `skills: []` 或 `skills:` | `--no-skills` | 关闭技能 |
| `skills` | 名字不存在 | `skills: nope` | 运行失败 | 硬错误：`pier: error: skill 'nope' not found in ...`，不会静默跳过 |
| `skills` | 写成路径 | `skills: ./my-skill` | 运行失败 | 名字不许含 `/`、不许以 `.` 开头；路径用 `skillPath` |
| `skillPath` | 不写 | （无） | 无 | |
| `skillPath` | 相对路径 | `skillPath: ../skills/review` | `--skill <绝对路径>` | **相对 agent md 所在目录**，不是 cwd |
| `skillPath` | 绝对 / `~` | `skillPath: ~/skills/review` | `--skill /Users/.../review` | 展开后必须存在 |
| `skillPath` | 指向不存在 | `skillPath: ./missing` | 运行失败 | 硬错误 `skillPath not found: ... (resolved ...)` |
| `skills` + `skillPath` | 同写 | 两者都有 | `--no-skills`（仅当 skills 为空）+ 两种 `--skill` | 合并去重；顺序：先 `skills` 解析结果，再 `skillPath` |
| `extensions` | 不写 | （无） | 无 | 不干预：Pi 自己发现扩展 |
| `extensions` | 写空 | `extensions: []` 或 `extensions:` | 只有 `--no-extensions` | 内置示例都用它，避免继承环境里的扩展 |
| `extensions` | 写条目 | `extensions: ./tools/x.ts` | `--no-extensions --extension /abs/tools/x.ts` | 是**白名单**：先关自动发现，再逐个加 |
| `extensions` | 包或 URL | `extensions: npm:@scope/pkg@1.2.0` | `--extension npm:@scope/pkg@1.2.0` | `builtin:` `npm:` `git:` `http(s):` `file:` 与绝对路径原样透传 |
| `extensions` | 相对路径不存在 | `extensions: ./missing/x.ts` | 运行失败 | 像文件的（含 `/` 或 `.ts/.js/.mjs/.cjs/.py` 结尾或 `.`/`..`）不存在就报错 |
| `extensions` | 裸词 | `extensions: my-ext` | `--extension my-ext` | 不存在也原样传，交给 Pi 解析 |
| `subagentOnlyExtensions` | 单独写 | `subagentOnlyExtensions: ./x.ts` | `--no-extensions --extension /abs/x.ts` | 与 `extensions` 合并进同一个 `--extension` 白名单，同样会关自动发现 |
| `inheritProjectContext` | 不写 / `true` | （无） | 无 | 继承 Pi 的项目上下文（AGENTS.md 等），即默认行为 |
| `inheritProjectContext` | `false` | `inheritProjectContext: false` | `--no-context-files` | 只有显式 false 才加；`0/no/off` 也算 false |
| `inheritProjectContext` | 非法 | `inheritProjectContext: maybe` | 无（当作未写） | `validate` 报 `not a boolean` |
| `inheritSkills` | 不写 / `true` | （无） | 无 | 默认继承 |
| `inheritSkills` | `false` | `inheritSkills: false` | `--no-skills` | 与 `skills: []` 同效 |
| `timeoutMs` | 不写 | （无） | 无参数 | pier 默认 20 分钟截止期 |
| `timeoutMs` | 写 | `timeoutMs: 600000` | 无参数 | 正整数毫秒；到点 pier 杀掉 Pi 整棵进程树，exit 124，会话仍可用 `pier send <ref> "continue"` 续 |
| `timeoutMs` | 非法 | `timeoutMs: 20m` / `0` / `-5` | 加载即失败 | run 时 `pier: error: <path>: timeoutMs ...`；扫描目录时 `pier: note: skipping agent: ...` |
| 其它任意 key | 写了 | `advertise:` `async:` `launcher:` `acceptance*:` `memory:` `output:` `inheritGlobalContext:` 嵌套字段… | 无 | **静默忽略**；`validate` 和 `--dry-run` 会列出来（`pier: note: ignored frontmatter ...`） |

## 2. 三个完整例子

只读评审（最小可用）：

```markdown
---
name: sql-reviewer
description: Review SQL migrations for correctness and lock risk. Read-only.
tools: read, grep, find, ls
thinking: medium
---

You are a SQL migration reviewer.
Only review; never edit files. End with "OK to merge" or "Changes needed".
```

要改码、要 MCP、要长任务：

```markdown
---
name: worker
description: Implements a described change and runs the tests.
model: anthropic/claude-sonnet-4-5
thinking: high
tools: read, write, edit, bash, grep, find, ls, mcp__github__*
timeoutMs: 1800000
---

You implement the change the task describes, then run the narrowest test that proves it.
```

纯执行、无工具、不继承任何东西（内置 `agents/chore.md` 的写法）：

```markdown
---
name: chore
description: Runs only the commands the task names, in order.
tools: read, grep, find, ls, bash
thinking: low
systemPromptMode: append
extensions: []
inheritProjectContext: false
timeoutMs: 600000
---

You execute commands exactly as instructed and report what happened.
```

## 3. 解析规则（写之前值得知道）

- 只支持**顶层扁平 key**：`key: value`。嵌套对象（pi-subagents 的 `acceptance:` 之类）不会被读到，等于忽略。
- 列表三种写法等价：
  ```yaml
  tools: read, grep            # 逗号分隔
  tools: [read, grep]          # 流式列表
  tools:                       # 块列表
    - read
    - grep
  ```
  条目两侧引号会被去掉；块列表条目里 ` #` 之后会被当注释剥掉，加引号可保留。
- 值支持引号、块标量 `>` / `>-` / `|` / `|-`；CRLF 与 BOM 都能容忍；`#` 开头的整行是注释。
- 没有 frontmatter 块：`--agent-file` 仍可用（全部字段取默认，name = 文件名），
  `pier agents validate` 会报 `missing frontmatter block`。
- body（frontmatter 之后的内容）超过 100,000 字节 → 报错；body 为空 → 不发
  `--system-prompt`，但 pier 仍追加 report contract，`validate` 报 `empty body`。
- Pi 不持久化 system prompt / tools / skills / extensions / 截止期，所以 pier 把这些
  flag 存在会话 sidecar 里，`pier send` 原样重放：**改 agent 文件不影响已建会话**，
  续跑要么 `send`，要么新开一次 `run`。

## 4. 错误落在哪里

| 检查 | 命令 | 表现 |
|---|---|---|
| 结构类（name、body、thinking、systemPromptMode、timeoutMs、布尔值、工具名、无效字段） | `pier agents validate x.md` | 列出 `errors` / `warnings`，有 error 退出 1 |
| 会被静默忽略的字段 | `pier run ... --dry-run` | `pier: note: ...` + 完整 argv |
| 资源解析失败（未知 skill、skillPath/extension 不存在、timeoutMs 非法） | `pier run` | `pier: error: ...`，退出 2，Pi 不启动 |
| name / thinking / systemPromptMode 写错但直接 run | `pier run` | 不拦：原样发给 Pi，由 Pi 报错（`systemPromptMode` 例外，静默按 replace） |
