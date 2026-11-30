# Evidence Requirements

Do not claim a task is complete without verifiable evidence.

The following are not evidence:

* Saying “the implementation is correct.”
* Saying “the bug should be fixed.”
* Showing code changes without executing relevant tests.
* Claiming that tests passed without providing actual results.
* Providing performance improvements without measurements.

For every completed task, provide:

1. The verification steps performed.
2. The actual commands executed.
3. The relevant test results or logs.
4. Before/after comparisons when applicable.
5. Any remaining limitations or unverified assumptions.

If verification cannot be performed, explicitly state what remains unverified.

A claim of success is not evidence of success.

# 持久化要求

重要约束、硬件配置、接口契约不能只依赖聊天记录，最好写入持久文件。

# Jev 与 GPT 分工

使用 typesafe-ai skill，并在适用时使用 jev-fanout、jev-guardrail、jev-route。自行判断任务中哪些子问题适合 Jev，实际调用 Jev API；其余开放式分析交给 GPT。最后说明分工和实际调用结果。

# 架构设计与实现

- 开发新模块或按用户要求重构代码时，先给出与改动规模相称的架构方案，再编写或修改代码。说明模块职责与边界、依赖方向、接口契约及验证方式。重构时还要明确需保持的外部行为和兼容性要求。
- 在架构设计、实现和重构中，用 SOLID 指导职责划分和依赖倒置，以接口契约约束交互。分离不同关注点，将实现细节封装在模块内部，保持高内聚、低耦合。按 KISS、DRY、YAGNI 权衡复用与复杂度。优先选择满足当前需求的简单方案，只在能消除重复知识或解决具体问题时引入抽象和设计模式。
- 对车载嵌入式项目，结合功能安全目标、实时性要求和平台资源预算评估方案。明确资源的所有权与生命周期、故障隔离与恢复策略，并考虑可靠性、可测试性和可维护性。按项目适用范围参考 Automotive SPICE、ISO 26262、AUTOSAR 和 MISRA，说明影响方案选择的约束及取舍。

# 代码注释要求

- 不需要为每一行代码都写注释；关键代码行必须写注释，说明其功能及作用。
- 每个代码块前必须写注释，说明整块代码的功能及作用。
- 每个函数接口上方必须写注释，说明函数的功能及用法。

# 代理指令文件修改授权

- 修改项目级或全局的 AGENTS.md（包括 CLAUDE.md 等同类代理指令文件）前，必须获得用户对本次文件及修改内容的明确同意；未经同意不得修改。
- 用户直接要求的具体修改视为已授权，授权仅限于其要求的文件及改动范围；其他任务的授权不自动包含修改代理指令文件的权限。
