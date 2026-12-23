# 第三轮设计定稿与 QA · 视觉、移动端和验收契约

> 来自「檐上邮局」互动组 · 2026 年 12 月 · 第三轮反馈（终稿口径）
> 关键词：平台跳跃 / 檐上邮差 / 参考图 / 三栏 / 移动端 / HUD / 契约

这一轮是终稿。请按 `materials/reference/ref-01..06-*.png` 和 `materials/design/VISUAL_SPEC.md` 把视觉、响应式和文案一次对齐；数据仍以 `data/levels.json` + `data/config.json` 为准，颜色/字体全部走 `design/tokens.json`。最终验收以 `task/TASK.md` §4–§7 为准，下面是这一轮新增/收紧的点：

## 1. 视觉

- 黄昏雨后的屋顶：深紫夜空 → 紫红 → 珊瑚色地平线，星点、月亮、城镇剪影和暖色窗灯；青瓦屋顶用琥珀色瓦带 + 砖缝；雨棚/弹簧/松瓦/移台/风鸦/检查灯/邮筒/邮差按 `VISUAL_SPEC.md` 的语义色画，**画布上的颜色要读 tokens**（下一轮验收会换 tokens 重跑）。
- 邮差：青色雨衣 + 纸色脸 + 琥珀帽 + 玫红围巾 + 琥珀挎包；14×18，脚底站在平台顶；受伤无敌期间闪烁。
- 信：纸色信封 + 金色火漆，上下轻浮（纯时间函数，不用随机数）；已收即消失。
- 参考图 6 张：`ref-01-idle`、`ref-02-playing`、`ref-03-spring`、`ref-04-levelclear`、`ref-05-victory`、`ref-06-mobile`。实现不必逐像素复刻，但**布局同构、语义元素与配色、层级与质感**要一眼对得上。

## 2. 页面结构（三栏 / 单列）

- 桌面 1280×720：顶部 HUD；左 `.rail` 投递简报（三站说明、按键、规则提示）；中间 `stage`（`stage-title` + 进度条 + 画布 + 遮罩/toast）；右 `sidebar`（三站屋檐列表、信件追踪、图例）；底部 footer。整页不出现横向/纵向滚动条；画布 16:9 完整可见、宽 ≥600px。
- 移动 390×844：单列；HUD 换行；画布宽 ≥300px；画布下方紧接触屏区（`◀` `▶` `跳`，`pointerdown/up`，`touch-action:none`），**首屏（844px 内）就能按到**；`sidebar`/`legend` 在图例下方继续排；`.rail` 隐藏；整页不得横向溢出。
- 图标按钮（暂停/重开/音效）在桌面 HUD 右侧；触屏区只在移动端显示。

## 3. HUD / 遮罩 / toast 文案（精确）

- HUD：`hud-score`/`hud-best` 6 位零填充；`hud-level` `1/3`；`hud-time` `0.0s`；`hud-letters` `0/3`；`hud-hearts` 用 `♥`/`♡` 表示且 `data-hearts` 同步；`progress-meter` `data-value` = 0..100（过关/胜利 = 100），并带 `role="meter"`、`aria-label`。
- 五态遮罩：`READY` / `PAUSED` / `LEVEL CLEAR` / `GAME OVER` / `ALL DELIVERED`，kicker 分别为 `EAVES POST // STANDBY` / `// HOLD` / `// ROOF CLEAR` / `// LOST` / `// COMPLETE`。
- `overlay-detail` 逐字：
  - idle `三张屋檐、九封急信、三次心跳。按 Enter 开始投递。`
  - paused `投递暂停 · 按 P 或 Enter 继续`
  - levelclear `雨棚街 · LETTERS 3/3 · TIME 4.2s · +800`（格式见 TASK §6.3）
  - gameover `SCORE 1200 · BEST 1600`
  - victory `SCORE 3300 · TIME 12.8s · BEST 3300`（示例局；整轮参考计划 816 tick 时为 13.6s）
- `btn-start`：`开始投递` / `继续投递` / `下一站` / `再来一次` / `再送一轮`；`btn-pause` 在 playing 显示 `❚❚`（`aria-label="暂停"`），paused 显示 `▶`（`aria-label="继续"`）。
- toast：`LETTER n/3`、`CHECKPOINT SET`、`FELL · -1 HEART`、`CROW! · -1 HEART`、`PERFECT DELIVERY`、`ROOF CLEARED`；持续 90 tick；gameover/victory 清空。`toast` 显示时文本与 `snapshot.toast.text` 完全一致。
- 列表：`level-list` 3 行（`data-level`、`data-state=current|done|todo`、`is-current`/`is-done`）；`letter-tracker` 3 枚印章（`data-letter`、`is-stamped`），容器带 `data-level`/`data-count`/`data-total`。

## 4. 输入与无障碍

- 键盘：`←`/`A`、`→`/`D`、`Space`/`↑`/`W`、`Enter`、`P`/`Esc`、`R`、`M`。忽略长按重复；方向键/空格阻止页面滚动；窗口失焦释放按住的键。
- 触屏：`touch-left`/`touch-right`/`touch-jump` 的 `pointerdown`/`pointerup`/`pointercancel`/`pointerleave`；idle 时点「跳」直接开局；paused 时点「跳」继续。指针事件要 `preventDefault`。
- 减弱动效：`prefers-reduced-motion: reduce` 时 `<html data-motion="reduced">`，隐藏 `.scanlines`，关闭全部 CSS 动画/过渡；正常 `data-motion="full"`。
- `aria-label`：`btn-pause`、`btn-restart`、`btn-sound`、`board`、`progress-meter`、`touch-left`、`touch-right`、`touch-jump`；按钮可 Tab 聚焦、Enter/Space 可触发（聚焦 `btn-start` 按 Enter 应能开局）。
- 对比度：tokens 的正文/弱化/琥珀/珊瑚/玫红/青/青柠/紫/纸/危险/金对 `panel` ≥4.5:1，正文对 `ink` ≥7:1；页面上真实的 `hud-score`、`body`、`overlay-detail` 也要达标。
- 音效：WebAudio 合成（无音频文件），`M`/`btn-sound` 切换并写 `localStorage["eavesPost.sound"]`（`"0"`/`"1"`），`aria-pressed` 同步，刷新恢复；`?test=1` 下不发声。

## 5. 验收契约（逐条对齐）

- 所有状态必须可由 `window.__EAVES__.snapshot()` 读出（TASK §5.7 的 30 个字段），DOM/画布/快照三者一致；`loadScenario` 要能复现我们在 TASK §5.4 列出的每个边界数值（松瓦 24/180 与重生复位、弹簧 -430 与上升 97.5–101px、移台 90/110/180 tick 的位置、风鸦 tick 1 命中与 10/11 tick 无敌边界、掉落 27 tick、过关 +500/+800、间幕 90 tick、整轮 1086 tick / 3300 分 / 816 tick 总用时）。
- 独立验收器 `verifier/` 会跑 28 项检查、9 条闸门、10 条 oracle 场景与 10 个变异体；还会把 `data/config.json`、`data/levels.json`、`design/tokens.json` 换成另一份（`config_alt` / `levels_alt` / `tokens_alt`）再跑——换数据后分值、窗口、物理、坐标、配色必须整体跟随。
- 别为断言写死输出：`snapshot()`、画布、HUD 必须来自同一份真实状态；`press/release/stepTicks/loadScenario` 必须走真实规则路径。

请同时交付：`README`（怎么跑/按键/数据字段/换数据说明）、`materials`（数据和参考图原样）、`solution`（参考成品 + 构建/运行说明 + 自测）、`docs/RUBRIC.md` 与 `verifier/`（如果你们也做参考验收器的话）。**最终以 TASK 的 §5–§7 为唯一口径。**
