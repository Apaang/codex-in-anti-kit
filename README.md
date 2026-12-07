# codex-in-anti-kit

> 在 **Antigravity** 中一键部署 **Codex Worker**（MCP App 实时进度面板 + 白名单配置隔离 + Windows/长任务稳定性增强 + 默认分工与前端审美协作规则）。

基于上游 [Silhouette-my/codex-in-anti](https://github.com/Silhouette-my/codex-in-anti) 与 `codex-worker` CLI 兜底技能打包增强，**零第三方 Python 依赖**（仅需 Python 3.11+ 标准库），方便在多台电脑之间一键复现。

---

## 一句话让 Agent 自动安装（推荐）

把下面这段话直接发给新电脑上的 **Antigravity** 即可自动完成安装与体检：

```text
请从 https://github.com/Apaang/codex-in-anti-kit 克隆仓库到临时目录，阅读 README.md 后运行 install.py 帮我安装 codex-in-anti 插件、Codex Worker 隔离配置和默认路由规则（自动探测本机 Python 3.11+ 绝对路径写入 mcp_config.json，保留我原有 GEMINI.md 的其他内容），装完运行 doctor 体检并把结果和后续需要我做的步骤告诉我。
```

### 给 AI Agent 的执行指引（For AI Agents）

如果你是正在执行上述请求的 Agent，请按以下顺序操作：

1. 克隆本仓库到临时目录（例如 `$TMP/codex-in-anti-kit`），不要污染用户业务仓库。
2. 找到本机真实可用的 **Python 3.11+** 路径（Windows 上请避开 `WindowsApps\python.exe` 空壳）。
3. 运行：
   ```bash
   <python3.11+> install.py
   ```
   - 如用户只想保留自己原有的 `~/.gemini/GEMINI.md` 不追加规则，可加 `--no-gemini-rules`。
   - 如用户本机已有定制好的 `~/.codex/worker.config.toml` 且不想覆盖，可加 `--keep-worker-config`。
4. 检查 `codex_run.py doctor` 输出：
   - 若 `auth.ok` 为 `false`，提醒用户在终端运行 `codex login` 完成 OpenAI Codex 登录；
   - 若 `codex_bin.ok` 为 `false`，提醒用户先安装 OpenAI Codex CLI；
   - 安装完成后提醒用户**重启 Antigravity** 并在 Plugins Manager 确认 **Codex Worker (`codex-in-anti`)** 已启用。
5. 清理临时克隆目录。

---

## 包含哪些增强与组件

| 组件 | 安装目标路径 | 作用 |
| --- | --- | --- |
| **Codex Worker 插件 + MCP** | `~/.gemini/config/plugins/codex-in-anti/` | 注册 `start_codex_task`、`wait_codex_task`、`open_codex_panel` 与实时内嵌面板，自带 `codex-worker-mcp` Skill |
| **隔离 Worker 配置** | `~/.codex/worker.config.toml` | 默认 `gpt-6.2-sol` + `high` + `priority`（Fast），按复杂度显式分级路由至 `medium`/`high`/`xhigh`/`max`·`ultra`；配合 `--ignore-user-config` 仅白名单透传必要配置，跳过桌面插件/记忆/MCP 节省上下文 |
| **分工与二审规则** | 追加/幂等更新到 `~/.gemini/GEMINI.md` | 主控直做前端 UI/UX 与中小改动（≤~150 行），Codex 专攻高危核心后端/跨文件摸底/重大方案只读二审（Architecture Critic），内置验证收敛、去废话与前后端防御分离约束 |
| **CLI 兜底技能** | `~/.gemini/config/skills/codex-worker/` | 当 MCP 不可用或需要通过 stdin 传递 >16KB 超长 Spec 时自动降级使用 |

### 相比原版的主要稳定性补丁

- **Windows 沙箱与代理透传**：`codex_run.py` 在 `--ignore-user-config` 隔离模式下白名单透传 `[windows].sandbox = "elevated"` 与 `features.respect_system_proxy`，解决 Windows 下 Codex 子命令报 `blocked by policy` 的问题。
- **Windows 文件锁防假死**：`mcp_server.py` 的 `state.json` 写入改为每线程独立 `.tmp` + `OSError`/`PermissionError` 重试，外层加 `try/finally` 确保 `done_event` 必被唤醒。
- **绕开 Antigravity 3 分钟 MCP 硬超时**：单次 `wait_codex_task` 最长等待 120s 后返回 `wait_timed_out: true`（`isError: false`）并提示继续等待；等待调用派发到独立守护线程，不再阻塞面板实时事件轮询；单任务默认总超时提升至 1200s（20 分钟）。
- **分级 `effort` 路由与反过度防御**：默认思考深度收敛为 `high`（`worker.config.toml` 与 CLI fallback 均对齐 `high`），高危域/疑难根因显式升档 `xhigh` 或 `max`/`ultra`（可选 `gpt-6.2-astra`）；内置验证收敛（仅跑定向测试切片，禁止擅自扩跑 10 分钟+ 全量回归）、去防御性套话与前后端防御分离约束，并提供方案二审（Architecture Critic）专用模板。
- **幂等安装与安全保护**：`install.py` 绝不读取或覆盖 `~/.codex/auth.json` 和主 `~/.codex/config.toml`；修改已有 `worker.config.toml` 或 `GEMINI.md` 前自动生成 `.bak.<timestamp>` 备份；`GEMINI.md` 通过标记锚点幂等更新。

---

## 手动命令行安装

### 前置条件

- **Python 3.11+**（内置 `tomllib`，无需安装任何第三方依赖）
- **OpenAI Codex CLI**（已完成 `codex login` 登录）
- **Antigravity**

### Windows (PowerShell)

```powershell
git clone https://github.com/Apaang/codex-in-anti-kit.git "$env:TEMP\codex-in-anti-kit"
python "$env:TEMP\codex-in-anti-kit\install.py"
```

> 如果 `python` 指向了微软商店空壳，请直接用真实路径运行（例如 `C:\Users\<用户名>\AppData\Local\Programs\Python\Python313\python.exe`）。

### macOS / Linux

```bash
git clone https://github.com/Apaang/codex-in-anti-kit.git /tmp/codex-in-anti-kit
python3 /tmp/codex-in-anti-kit/install.py
```

### 常用安装选项

```bash
# 安装时顺便指定其他默认模型 / 思考深度 / 速度档位
python3 install.py --model gpt-6.2-sol --effort high --service-tier priority

# 只预览不写入
python3 install.py --dry-run

# 不修改 ~/.gemini/GEMINI.md
python3 install.py --no-gemini-rules

# 保留已有的 ~/.codex/worker.config.toml
python3 install.py --keep-worker-config
```

安装后**重启 Antigravity**，在 Plugins Manager 确认 **Codex Worker (`codex-in-anti`)** 已开启即可。

---

## 修改模型、思考深度与速度

编辑 `~/.codex/worker.config.toml` 顶部即可，**无需重启 Antigravity**（每次任务实时读取）：

```toml
model = "gpt-6.2-sol"
model_reasoning_effort = "high"    # low | medium | high | xhigh | max | ultra
service_tier = "priority"          # default (Standard) | priority (Fast) | ultrafast (Ultrafast)
```

改完可随时运行体检验证实际生效的白名单参数：

```bash
python3 ~/.gemini/config/plugins/codex-in-anti/server/codex_run.py doctor
```

---

## 致谢与协议

- 上游 MCP App 插件与隔离框架：[Silhouette-my/codex-in-anti](https://github.com/Silhouette-my/codex-in-anti)（MIT License）
- CLI 兜底技能：`codex-worker` by Bingcai Liu（MIT License）
- 本仓库同样采用 [MIT License](./LICENSE)。
