# 首次配置与依赖安装

## 1. 先收集用户配置

配置路径：有 `XDG_CONFIG_HOME` 时使用其下的 `italent-meal-allowance/profile.json`；否则使用 `~/.config/italent-meal-allowance/profile.json`。`~` 表示当前用户主目录，不使用创建本技能者的绝对路径。

文件不存在、JSON 损坏、字段为空或缺少任意必填项，都视为配置尚未完成。首次询问示例：

> 首次使用需要你提供：①餐补工作簿链接，②iTalent 考勤入口链接，③预期员工姓名。请一次发给我。

本次请求已提供部分字段时，只询问其余字段。三项未齐全前停止，不打开考勤页、不读取餐补表，也不写入业务数据。完整姓名或链接不要从旧聊天和本技能的历史案例中补猜。

收到三项后，去除首尾空白；两个链接必须是完整的 HTTPS 地址，有主机名且不含 URL 用户名或密码。餐补链接应为飞书 `/sheets/` 或 `/wiki/` 资源；考勤入口应为用户提供的 iTalent 页面。无法识别或员工姓名为空时，说明具体问题并请求更正。URL 格式有效不代表当前账户拥有访问权限，后续仍需核对。

按以下字段保存用户实际输入：

| 字段 | 含义 |
| --- | --- |
| `workbook_url` | 餐补工作簿链接，保留用户明确指定的工作表参数 |
| `attendance_url` | iTalent 考勤入口链接 |
| `expected_employee` | 预期员工姓名 |

本机文件只保存这三项，不保存密码、Cookie、访问令牌或临时跳转会话参数。目录权限使用 `0700`，文件权限使用 `0600`；只在三项有效后写入完整 JSON。配置不放入技能目录，因此同步或更新技能不会带走个人配置。没有持久文件访问能力时明确说明限制，当次使用用户输入，不假装已经保存。

已有完整配置时直接复用；新任务覆盖值以本次要求为准。只有用户明确要求修改默认配置时，才持久更新已有配置。

## 2. 检查实际安装状态

配置完成后、读取业务数据前，检查当前可用技能清单和实际 `SKILL.md` 文件。Codex 常用安装位置为 `${CODEX_HOME:-$HOME/.codex}/skills`，也要识别 `~/.agents/skills` 或当前平台已列出的技能根目录。可读取的现有技能直接复用；不能仅因本轮清单未刷新就反复安装。只安装缺失项，不覆盖用户定制版本，不修改插件缓存或其他无关技能。

| 依赖 | 何时需要 |
| --- | --- |
| `lark-shared` | 所有飞书操作 |
| `lark-sheets` | 读写餐补电子表格 |
| `lark-wiki` | 餐补链接路径包含 `/wiki/` |
| `agent-browser` | 读取 iTalent 必需；技能和同名命令均需可用，其他浏览器工具不能替代 |

发现缺失的飞书 CLI 或配套技能后，由 agent 按下节指定的官方指南执行安装并验证；其他依赖按各自说明处理。不要把可以自行完成的安装交给用户手工执行，不编造安装来源。

## 3. 按官方指南安装飞书 CLI 和配套技能

飞书安装任务统一使用以下入口：

> 帮我安装飞书 CLI：https://open.feishu.cn/document/no_class/mcp-archive/feishu-cli-installation-guide.md

由 agent 实际打开并读取上述官方指南，按照其当前内容完成缺失的 CLI、运行时和配套技能安装，不把这句话转交用户执行。安装命令、技能来源及流程以指南为准；指南无法读取时报告实际错误，不能声称安装完成。

- 先检查已有安装、应用配置和登录状态，只补齐缺失项，复用可用配置，不为本次任务无条件升级或新建应用，也不覆盖用户定制技能。
- 安装 CLI 和安装配套技能分别验收：确认 `lark-cli --version` 可执行，所需飞书技能的实际 `SKILL.md` 及其引用文件可读取；Wiki 链接另需对应技能。读取安装后的技能说明再操作。
- 首次应用配置、登录和授权按官方指南及 `lark-shared` 执行。需要浏览器交互时由用户完成；已有有效配置和授权时跳过重复初始化。按实际任务申请权限，不自行扩大范围，不输出应用密钥或访问令牌。
- 安装完成后执行 `lark-cli auth status`，并按当前技能文档核对用户身份及目标资源权限；程序安装成功不代表已登录或有表格访问权限。
- 安装或认证失败时保留已执行命令和脱敏错误，查明原因后按指南处理；同一阻塞再次出现就停止。不要让用户手工寻找安装包或复制安装命令。

## 4. 安装和验证 agent-browser

读取 iTalent 必须使用 `agent-browser`。先检查当前宿主能否读取该 Skill 的 `SKILL.md`，再用 `command -v agent-browser` 检查 CLI。只补齐缺失项。没有本机命令执行能力时，报告原因并停止读取考勤和写表。

若命令缺失，先确认 Node.js 和 npm 可用，再按[官方安装说明](https://agent-browser.dev/installation)安装。安装后确认 npm 全局命令目录在 PATH 中，不改写 `HOME` 或 `CODEX_HOME`。

```bash
# 只在命令缺失时执行。复用当前 Chrome 无需另外下载测试浏览器。
npm install -g agent-browser
```

若技能文件缺失，优先从已安装的 npm 包复制匹配版本的官方 Skill。下例使用共享技能目录，其他宿主按实际发现路径调整。先核对源文件的名称、描述和正文，只写入尚不存在的目标。

```bash
# 校验官方包内的入口文件。工作流正文由 CLI 按版本提供。
source_skill="$(npm root -g)/agent-browser/skills/agent-browser/SKILL.md"
target_dir="$HOME/.agents/skills/agent-browser"
test -s "$source_skill" && grep -qx 'name: agent-browser' "$source_skill" &&
  grep -q '^description: .' "$source_skill" && grep -q 'skills get core' "$source_skill" &&
  mkdir -p "$target_dir" && (set -C && cat "$source_skill" > "$target_dir/SKILL.md") &&
  cmp "$source_skill" "$target_dir/SKILL.md"
```

若 CLI 来自其他安装渠道或包内缺少入口，按[官方技能说明](https://agent-browser.dev/skills)从 `vercel-labs/agent-browser` 仅安装 `agent-browser` 到缺失的宿主，保留现有定制版本。读取实际的 `SKILL.md` 并执行 `agent-browser skills get core`。安装过程不自动授予浏览器权限，不开启录制或云浏览器。

## 5. 安装后的验收与失败处理

1. 逐个确认需要的技能存在可读取的 `SKILL.md`，并可解析 `name`、`description`；所引用的本地参考文件也要能读取。
2. 读取新安装技能及所需参考文档，再执行后续操作。当前技能清单可能下一轮才刷新，文件已安装时按实际路径读取，不能在同一轮重复安装。
3. 检查 `lark-cli --version`、`agent-browser --version` 和对应帮助是否能正常返回；随后读取浏览器技能，用 `agent-browser` 实际连接 Chrome，并核对 iTalent 页面、登录员工和考勤月份。版本命令成功不证明连接、考勤读取或业务访问成功。
4. 安装失败时先查明原因，按对应官方指南或依赖说明处理；遇到相同阻塞就停止，返回缺失技能、已尝试的安装方式、已执行命令和实际错误，以及确实需要用户处理的权限或认证事项，不要求用户打开安装链接手动安装。未确认依赖可用前，不执行餐补表写入。
