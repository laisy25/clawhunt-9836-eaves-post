# 输入素材（materials）

这是「EAVES POST · 檐上邮差」题目（ClawHunt #9836）的**输入素材**：解题者拿到 `task/` + `materials/` 即可开始实现，不需要 `solution/` 或 `verifier/`。

| 路径 | 内容 | 说明 |
| --- | --- | --- |
| `data/levels.json` | 三站屋檐布局：平台/单向雨棚/移台/弹簧/松瓦/风鸦/信件/检查灯/邮筒/出生点 | 原样复制到提交根 `data/levels.json`；`C2` 会替换它 |
| `data/config.json` | 物理 + 规则 + 存储键（重力 900、跑速 132、跳 280/截断 120、土狼 6、缓冲 5、弹簧 430、3 心、无敌 45、信 100、过关 500、完美 300、间幕 90、toast 90、松瓦 24/180…） | 原样复制到提交根 `data/config.json`；`C1` 会替换它 |
| `design/tokens.json` | 20 语义色 + 字体 + 圆角 | 原样复制到提交根 `design/tokens.json`；`C2` 会替换它 |
| `design/VISUAL_SPEC.md` | 视觉规格：色义、画布场景层次、采样锚点、三栏/单列布局、遮罩/toast、参考图场景 | 与参考图配套阅读 |
| `reference/ref-01..06-*.png` | 6 张参考图：idle / playing / spring / levelclear / victory / mobile | 1280×720 ×5 + 780×1688（390×844@2x）×1 |
| `render_reference.py` | 仅供出题方在完整仓库中复核，依赖同级 solution/，解题者无需运行。参考图渲染与复跑脚本：`--check` 重新渲染并对比哈希/容差 | 需要 Python 3 + Playwright + Pillow + Chromium；服务 `solution/` |
| `SHA256SUMS` | 素材哈希清单（数据/token/规格/渲染脚本/6 张参考图） | `sha256sum -c` 或 Python 校验 |

## 使用顺序

1. 读 `../task/TASK.md`（§4 功能、§5 规则、§6 DOM/HUD、§7 验收）与 `../task/feedback/round-1..3.md`（原始需求演进）。
2. 用 `data/`、`design/tokens.json`、`reference/` 与 `VISUAL_SPEC.md` 实现提交根（零构建、零外网）。
3. 自测建议覆盖 TASK §5.4 的每个边界；验证器 `../verifier/run_verifier.py`（评审侧）会换数据重跑。

## 素材来源与授权

全部原创/合成、零第三方素材、无真实个人数据；训练/评测/改写授权见仓库根 `SOURCES_AND_LICENSES.md`。参考图由 `render_reference.py` 从参考解确定性渲染，可用 `--check` 复现。
