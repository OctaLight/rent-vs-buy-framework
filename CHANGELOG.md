# 更新日志 (Changelog)

本仓库遵循 [Keep a Changelog](https://keepachangelog.com/) 约定，版本号遵循 [语义化版本 SemVer](https://semver.org/lang/zh-CN/)。

## [1.0.3] - 2026-12-11

### 修复
- **租金回报率标尺与 g* 矛盾**：README 与前端原将"租金回报率 ≥ 房贷利率（3%）"表述为"房价不涨也划算"的判据，但实测租金 18 万（回报率恰好 3%）时 `g* = 1.85% > 0`，房价不涨买房仍输；真正的临界是租金回报率约 **4.17%**。现将此指标降级为"现金流指示灯（非胜负判据）"，胜负判定统一看 `g*`
- **前端敏感性箭头写反**：`index.html` 敏感性说明原写"投资年化 ↑ → g* ↓"，实际方向为 ↑（1%→0.83%，10%→7.25%），且原括注描述的正是 g*↑、自相矛盾；已更正
- **毛资产口径税额展示误导**：`gross` 口径判定使用税前组合终值、投资税不参与计算，但 CLI 报告与前端仍显示该税额，易误读为"已扣税"；现 gross 口径下显示为"—（毛资产口径不扣税）"

---

## [1.0.2] - 2026-12-11

### 修复
- **CLI `--years` 崩溃**：所有 CLI 参数曾被统一按 `float` 解析，`--years 25` 会因 `range()` 收到浮点数而抛 `TypeError`；现 `years` 按 `int` 解析
- **盈亏平衡 g* 封顶**：`break_even` 二分区间原写死 `[-0.10, 0.30]`，投资回报 ≥35% 时 g* 静默返回 30%；改为动态向外扩界，高回报下 g* 可合理超过 30%
- **README 数字错误**：§7 毛资产口径 g* 由错误的 `3.331%` 修正为 `3.290%`（与代码输出及 §5 表格一致）

### 新增
- **跨语言对账测试**：`tests/test_parity.py` 抽取 `index.html` 中真实的 `simulate`/`breakeven` 函数，与 Python 引擎在 7 组场景（含高回报扩界、短年限、gross 口径、负组合）逐字段比对，纳入 CI
- **参数范围校验**：Python API / CLI 与前端统一校验 `price>0`、`0≤down_pct≤100`、`years` 为正整数、利率/税率/成本非负、增长率 >−100%；非法输入明确报错，不再静默产出负贷款
- **负组合提示**：当租金高于月供导致租房组合为负时，CLI 报告与页面给出提示
- **第 15 年现金流标注修正**：年限 <15 年时按实际年限标注（如"第 10 年"），不再错标
- **回归测试**：新增 `tests/test_regressions.py`（CLI years、g* 不封顶、参数校验、负组合、年限标注）

### 变更
- CI 增加 Node.js 环境并运行对账测试；CLI 回归增加 `--years` 与高回报场景
- 更正 1.0.1 中"消除 HTML/Python 双份重复"的表述：HTML 仍为独立 JS 实现，一致性由对账测试保障

---

## [1.0.1] - 2026-08-28

### 新增
- **模型模块化**：将 Python 核心逻辑抽离至 `model.py`，`rent_vs_buy_model.py` 作为 CLI 入口 import 复用（HTML 仍为独立 JS 实现）
- **pyproject.toml**：标准化 Python 包管理，支持 `pip install -e ".[dev]"` 安装开发依赖
- **边界条件测试**：零利率月供、房产税扣减、零投资收益免税、短年限、极小房价、gross 口径 g* 一致性、CLI `--config` JSON 加载（13 项覆盖）
- **HTML 参数约束**：首付比例 `<input min="0" max="100">`，年限 `<input min="1" max="60">`，防止非法输入导致浏览器异常
- **CI 升级**：Python 矩阵扩展至 3.9~3.13，改用 `pytest tests/ -v` 标准路径

### 修复
- `test_zero_loan_rate` 浮点精度容差修正（`interest≈0` 而非严格 `==0`）
- `test_cli_config_file` Windows 下 CLI 输出编码问题修复（`errors="replace"`）

---

## [1.0.0] - 2026-08-22

首个正式发行版。基于微信文章《租房30年和贷款30年买房，哪个更划算》提炼的「租房 vs 买房」参数化财务权衡分析框架——把"租房 X 年"与"贷款 X 年买房"两套现金流逐月模拟、月度复利，输出盈亏平衡门槛 `g*`、核心标尺与敏感性分析，辅助决策而不给结论。

### 新增 (Added)
- **Python 引擎** `rent_vs_buy_model.py`：纯标准库实现，`dataclass` 参数 + `simulate` / `break_even` / `report`，支持 CLI（`--basis net|gross`、`--config`、逐参数覆盖）与 `import` 为库。
- **交互页面** `index.html`：零安装，改任意参数实时出结果（胜负判定、情景表、敏感性柱状图、租金回报率标尺红绿灯、实际购买力）。
- **双口径一致**：同组输入同时驱动判定与盈亏平衡门槛 `g*`，「净收益」（扣购置/持有/房产税/卖房/投资税）与「毛资产」可一键切换，口径不自相矛盾。
- **6 项成本建模**：一次性购置成本、随通胀增长的持有成本、房产税、卖房成本、投资所得税、租金涨幅。
- **文档** `README.md`：假设、参数表、数学模型公式、指标判读、Python/HTML 用法、局限与扩展点；含 `g*` 敏感性速查表与 Mermaid 数据流图（GitHub 原生渲染）。
- **CI** `.github/workflows/ci.yml`：GitHub Actions，Python 3.11 / 3.12 / 3.13 矩阵，运行模型 CLI 与测试套件 `tests/test_model.py`（6 项回归）。
- **社区模板**：Issues（`bug_report.yml` / `feature_request.yml`）与 `PULL_REQUEST_TEMPLATE.md`。
- **预览截图** `assets/preview.png`：playwright chromium 真实渲染（2x DPR 全页），嵌入 README；附 `scripts/shot.js` 可复用截图脚本。
- **Topics 标签**：`finance` / `python` / `decision-model`。
- **示例** `examples/default_scenario.md`：默认场景完整输出（净/毛双口径）。
- **MIT License** `LICENSE` 与 `.gitignore`（Python 忽略项）。

### 默认场景参数
苏州 600 万、首付 30%、30 年、利率 3%、投资年化 5%、租金年涨幅 0%。

**关键结论（由引擎实测）**
- 月供 **1.7707 万/月**，贷款 420 万。
- 房价年化涨幅需超过 **约 3.20%（净）/ 3.29%（毛）**，买房才不输给租房定投。
- 租金回报率 1.67% < 房贷利率 3% → 红灯：持有现金流为负，房价不涨即"赔钱货"。
- 默认参数下租房（定投）净胜约 **83.7 万**。

---

[1.0.3]: https://github.com/OctaLight/rent-vs-buy-framework/releases/tag/v1.0.3
[1.0.2]: https://github.com/OctaLight/rent-vs-buy-framework/releases/tag/v1.0.2
[1.0.1]: https://github.com/ZoranAop/rent-vs-buy-framework/releases/tag/v1.0.1
[1.0.0]: https://github.com/ZoranAop/rent-vs-buy-framework/releases/tag/v1.0.0
