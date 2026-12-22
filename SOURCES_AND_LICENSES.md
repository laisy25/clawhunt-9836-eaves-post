# 来源与授权（SOURCES_AND_LICENSES）

> 本文件覆盖 ClawHunt #9836「EAVES POST · 檐上邮差」题目包的全部素材、代码与成品；
> 明确授权范围包括 **AI 模型训练、评测与改写加工**。

## 1. 一句话

**全部原创/合成、零第三方素材、零真实生产数据、零个人隐私、零凭证。** 素材、代码与参考成品的来源可完整追溯（见下表与 `materials/SHA256SUMS`、`evidence/sha256sums.txt`、`identify.py` 指纹）。

## 2. 来源逐项

| 内容 | 来源 | 生成方式 | 许可 |
| --- | --- | --- | --- |
| 题目、验收标准、预算 | ClawHunt #9836 公开任务 | 平台代客户发布；本包按题面交付 | 题面事实 |
| 原始需求（三轮反馈） | 原创虚构委托「檐上邮局」 | 手写；`task/feedback/round-1..3.md`，与 `#10047/#10014/#11300` 的委托文本无重合 | CC BY 4.0 |
| 题面 `task/TASK.md` | 原创 | 手写；整合三轮反馈与数据/验收契约 | CC BY 4.0 |
| 三站布局 `data/levels.json` | 原创 | 手写坐标；经参考解 Node 模拟调参（整轮 1086 tick 可通关） | CC0 / CC BY 4.0 |
| 物理与规则 `data/config.json` | 原创 | 手写；数值经实跑校准（满跳 41.3px、弹簧 99.2px、移台 52px/180tick） | CC0 / CC BY 4.0 |
| 20 色 token `design/tokens.json` | 原创 | 手写；对比度用 WCAG 相对亮度脚本校验（正文 13.8:1、最低 danger 5.0:1） | CC0 / CC BY 4.0 |
| 6 张参考图 `materials/reference/ref-*.png` | 原创 | `materials/render_reference.py` 用参考解在 `?test=1` 下渲染（Canvas 全自绘、无外部素材）；同机可复现 | CC BY 4.0 |
| 视觉规格 `materials/design/VISUAL_SPEC.md` | 原创 | 手写；与参考图、`render.js`、`styles.css` 对齐 | CC BY 4.0 |
| 参考成品 `solution/**` | 原创 | `engine.js` 纯状态机 + `render.js` Canvas + `main.js` DOM 壳 + `styles.css`；**零构建、零外网、零运行时第三方** | MIT |
| 自测 `solution/tests/**`（80 条） | 原创 | pytest + Playwright（仅测试环境依赖，运行时不需要） | MIT |
| 验收器 `verifier/**`（28 项 + oracle + 10 变异体） | 原创 | 独立 Python 账本 + headless Chromium；**不 import 参考解** | MIT |
| 文档 `README.md` / `DESIGN_NOTES.md` / `docs/**` | 原创 | 手写 | CC BY 4.0 |
| 字体 | 系统字体栈（Segoe UI / PingFang SC / Microsoft YaHei / Noto Sans CJK / system-ui / Consolas） | 不打包、不下载字体文件 | 系统自带 |
| 音效 | WebAudio 实时合成（`main.js` 内振荡器 + 增益包络） | 无音频文件 | 原创（MIT） |
| 图标/图形 | 字符（`✉`、`♥`、`♡`、`◀`、`▶`）与 Canvas/CSS 自绘 | 无图标库/位图素材 | 原创 |

## 3. 授权汇总

- **代码**（`solution/` 源码与测试、`verifier/`、`identify.py`、`materials/render_reference.py`、`evidence/run_all.py`、`materials/render_reference.py`）：**MIT**，见 `LICENSE`。
- **文档、题面、数据、token、参考图**：**CC BY 4.0**，见 `LICENSE-DOCS.md`；`materials/data/*.json` 与 `design/tokens.json` 额外视为 **CC0 1.0**。
- **训练/评测/改写**：以上许可明确允许为 AI 模型训练、微调、评测、数据合成与题目改写而复制、分发、改编；署名保留「EAVES POST · 檐上邮差，ClawHunt #9836」即可。
- **合规声明**：不含真实生产数据、有效凭证、个人隐私、无权对外交付的第三方内容；不含外部链接资源/CDN/字体文件/音频/图片；全部内容可随本仓库公开。

## 4. 可追溯性

- `materials/SHA256SUMS`：素材哈希（数据、token、规格、渲染脚本、6 张参考图）。
- `evidence/sha256sums.txt`：交付物关键文件哈希（≥25 条，`F4` 逐条校验）。
- `identify.py --json`：整包内容指纹（`sha256("<path>:<sha256>\n"...)`）+ 关键文件哈希 + 与同批交付比对。
- `evidence/cross-check.txt`：与 `deliveries/clawhunt-*` 同批交付逐文件哈希比对，**相同内容哈希 0**。
- 参考图复现：`python materials/render_reference.py --check`（同机 OK；抗锯齿容差 ≤150 像素 / Δ≤10）。
