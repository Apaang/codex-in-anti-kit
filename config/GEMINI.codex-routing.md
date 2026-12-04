<!-- codex-in-anti-kit:start -->
# Codex Worker 默认分工规则

- **默认执行分工（`codex-in-anti` / `codex-worker`）**：凡涉及功能开发、重构、Bug 排查修复、测试编写/修复，或需要跨多文件探索/定位根因的调研任务，**默认使用 `codex-in-anti` 插件（`codex-worker-mcp`：`start_codex_task` + `wait_codex_task`）**委派给本地 Codex CLI 执行（大范围摸底先用 `mode="read-only"`，代码改动用 `mode="write"` 且默认 `persist=true` 便于返工；MCP 不可用或超长 Spec 时降级使用 `codex-worker` CLI 脚本），由 Antigravity 负责架构决策、任务约束、独立审查 `git diff` 与验收。
- **直接执行白名单（不走 Codex）**：仅一眼确定的微小改动（typo、文案、单行或几行显而易见的修改/简单配置）、前端视觉/交互设计与局部纯样式精修（见下方前端分工）、纯问答与方案讨论、文档/规范/Skill/OpenSpec 维护、Git 操作与收尾、独立运行检查命令，或用户明确要求直接修改时，由 Antigravity 直接完成。
- **前端审美与工程分工（视觉归 Antigravity，工程归 Codex）**：不把视觉审美决策交给 Codex 自由发挥，按任务性质分三类处理：
  1. **新页面 / 较大改版（四步接力）**：① 需要了解现有仓库时，先派 Codex（`mode="read-only"`）摸清前端栈、已有 Design Token/组件库与后端接口；② 由 Antigravity 亲自完成 UI/UX 设计并产出**锁死参数的精确设计规格**（色值、字号字重、间距圆角、布局骨架、交互与空/错/加载态；重要页面先出可预览原型确认），绝不只给抽象形容词；③ 将精确规格（必要时附关键样式片段）交由 Codex（`mode="write"`）找代码、拆组件、接状态/API 与补测试，并**明令禁止 Codex 擅自更改色值、字号、排版或套用默认模板**；④ 由 Antigravity 独立审查 `git diff` 并验收渲染效果，零星对齐/留白微调由 Antigravity 直接完成收尾抛光。
  2. **纯视觉美化 / 样式精修**：单页或局部组件的配色、布局、间距美化由 Antigravity 直接修改；跨多页批量统一换肤则先由 Antigravity 定死新 Token 与修改对照表，再派 Codex 批量替换。
  3. **纯前端工程任务**：不涉及审美决策的状态/逻辑 Bug、API 字段对接、TS 类型修复、表单校验、分页筛选、重构抽 Hook、前端单测，照常默认委派给 Codex。
<!-- codex-in-anti-kit:end -->
