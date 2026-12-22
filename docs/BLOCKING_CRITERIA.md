# EAVES POST · 阻断闸门（9 条）

> 配套 `docs/RUBRIC.md`。这 9 条是**闸门**：任意一条判「否」，`verifier/run_verifier.py` 直接给出 `status="gate_failed"`，无论其余检查拿多少分都不视为可交付。其余 19 条是一般项，失败时 `status="partial"`。
> 闸门集合（与 rubric 的 ✅ 列一致）：`A1, A2, B2, B5, B6, B7, B8, B10, E1`。

## A1 交付物与数据原样

- **条件**：提交根含 `index.html`、`styles.css`、`src/engine.js`、`src/render.js`、`src/main.js`、`README.md`；`data/levels.json`、`data/config.json`、`design/tokens.json` 与 `materials/` 语义完全一致；源码体量达交付水准。
- **为什么阻断**：改数据/缺入口等于换了一道题，后续所有判定都失去共同基准。
- **判定**：`A1`；逐文件存在性 + JSON 深度相等 + 源码体量门槛。
- **典型反例**：删掉 `design/tokens.json`；把起点从 `(24,202)` 改到别处；用空文件占位。

## A2 干净启动 / 零外网

- **条件**：`?test=1` 启动后无 pageerror、无 console.error、无任何跨源请求、`index.html` 无外链；idle 态 `overlay-title=READY`，280ms 后 `tick` 仍为 0。
- **为什么阻断**：依赖外网/带报错的成品在任何干净环境都无法验收；test 模式自动推进会让所有步进断言失真。
- **判定**：`A2`；监听 console/pageerror/request + idle 快照 + 静默等待。
- **典型反例**：引 CDN 字体/统计脚本；启动直接 playing；`?test=1` 仍按 rAF 推进。

## B2 碰撞与物理不变量

- **条件**：参考输入整轮 1086 tick 逐 tick 采样全部通过：状态有限、`|vx| ≤ maxRun`、`|vy| ≤ maxFall`、x 在 `[0,466]`、玩家不嵌入平台/移台/松瓦、`onGround` 时脚底必在某支撑顶面且 `vy=0`、不穿出画布下沿，最终无伤 `victory`。
- **为什么阻断**：平台跳跃的"可玩"底线是碰撞可信；穿墙/悬空/掉穿/被移台挤住都会让所有后续规则失去意义。
- **判定**：`B2`；`INVARIANT_RUN_JS` 在真实整轮输入上逐 tick 计算几何与速度不变量。
- **典型反例**：高速下落穿过 10px 平台；站边缘悬空仍算接地；移台把玩家推入墙里；掉出画布后仍 playing。

## B5 松瓦开裂 / 复位 / 重生重置

- **条件**：站上 c1 第 23 tick `cracking/timer=23` 未碎；第 24 tick `broken/respawnTimer=180` + `crumble` 事件 + 失去支撑；第 203 tick 仍 broken、第 204 tick `intact` + `crumble_restore`、玩家落在 p5（y=222）；带 cp1 时走出 p5 掉落 → `hurt`+`respawn` 到 (392,114) 且松瓦复位。
- **为什么阻断**：松瓦是本题唯一的"环境计时 + 状态机 + 重生清理"复合机制；错一处（提前碎、不复位、重生后仍碎）会让整题难度与可判定性失真。
- **判定**：`B5`；三组场景（开裂时刻、复位时刻、重生复位）。
- **典型反例**：踩上去就碎；180 tick 后不恢复；重生后 c1 还是破的；碎裂后玩家仍悬空。

## B6 信件 / 检查点 / 得分 / BEST

- **条件**：L1 收信事件精确 `{id:'L1',count:1,total:3,score:100,best:100}`、toast `LETTER 1/3`、HUD `000100`/`1/3`；L2 不重复计分且 `letters` 按数据顺序；L3 计数 3；cp1 一次性点亮、`CHECKPOINT SET`、盒外不触发；`loadScenario(score:500)` 抬 best、低分不回退、收信后 best=score、`startGame` 保留 best。
- **为什么阻断**：得分与信件是本题的"定量结果"核心；重复计分/顺序错/最佳分丢失都会让 rubric 的定量项与 oracle 失效。
- **判定**：`B6`；三封信 + 检查灯 + best 单调四组。
- **典型反例**：同一封信反复 +100；`letters` 按收集顺序乱序；检查灯每 tick 触发；低分结局把 best 拉低。

## B7 受伤 / 重生 / 无敌帧 / 结束

- **条件**：掉落第 27 tick `hurt(fall,hearts=2)`+`respawn`（无灯→(24,202)，有 cp1→(288,172)）、`invulnTicks=45`；风鸦第 1 tick 先点亮 cp1 再 `hurt(crow)`+`respawn` 到 (392,114)；`invulnTicks=10` 时前 10 tick 无伤、第 11 tick 受伤；末心风鸦/掉落 → `game_over`（reason/score/best 正确）、toast 清空、tick 冻结、左键被拒、`press('jump')` 重开且保留 best。
- **为什么阻断**：生命/重生/无敌/结束是一条完整状态机；错一处会出现"扣心不重生""无敌不生效""gameover 后还能动"等不可交付缺陷。
- **判定**：`B7`；掉落/风鸦/无敌窗口/两种 gameover 六组。
- **典型反例**：掉落后不扣心；重生到出生点而不是检查灯；无敌帧对风鸦无效；末心后仍可移动。

## B8 过关 / 奖励 / 连关 / 胜利

- **条件**：部分过关 +500（score 600、`ROOF CLEARED`、`phaseTimer=90`、progress 100）；第 90 tick 自动进下一站（`timeTicks=0`、total 累加、`level_start` tick 91、玩家 (24,207)）；完美过关 +800（score 1100、`PERFECT DELIVERY`）；`start`/`jump` 可跳过间幕且不耗 tick、不产生 jump；钟楼顶过关后第 90 tick → `victory`（tick 96、score 3300、timeTicks 766、toast 清空、progress 100、`stepTicks=0`、start 开新轮保留 best）；整轮 1086 tick：score 3300 / total 816 / 3 心 / 9 信 / clear 231·210·375 / 事件计数 `letter 9, checkpoint 4, spring 2, jump 10, clear 3, level_start 2, victory 1, hurt 0`。
- **为什么阻断**：过关/奖励/间幕/胜利是整题的骨架；间幕吞 tick、完美奖励错、胜利不终结都会让整轮定量结果不可信。
- **判定**：`B8`；部分过关/自动间幕/完美/跳过/胜利/整轮六组。
- **典型反例**：间幕不走或立即走；完美奖励没加；胜利后 `stepTicks` 还能推进；整轮少收一封信。

## B10 独立 oracle 账本 + 确定性

- **条件**：10 条 oracle 场景（掉落+检查灯、信件、风鸦重生、风鸦末心、部分过关+自动下一站、完美过关+胜利、完美过关+间幕、重开、暂停、整轮）的事件流与终态经**独立 Python 账本**重算 0 差异；两新页面同输入快照完全一致；重开后重放同一计划（除首事件 `start`/`restart` 外）快照全等。
- **为什么阻断**：本题作为评测题的价值在于"同输入 → 同结果、规则账目可独立复核"；任何事件字段与快照不一致、奖励账不平或非确定性都会让整题失去评测意义。
- **判定**：`B10`；`verifier/oracle.py`（不 import 参考解）逐事件重算 + 双页快照比对 + 重放比对。
- **典型反例**：`clear.score` 与快照累计分不一致；`victory.timeTicks` 不等于各站用时之和；同 seed/输入两次结果不同；restart 后残留旧事件导致状态漂移。

## E1 语义配色（画布采样）

- **条件**：按 TASK §7.3 在画布逻辑坐标取 19 个样点，全部命中：天空 `dark`；平台顶 `amber`；信 `paper`；邮差 `teal`；邮筒 `coral`；未亮检查灯非 `gold`、点亮为 `gold`；雨棚 `rose`；弹簧 `lime`；松瓦 `danger`；风鸦 `violet`；移台 `teal`；三站全部样点通过。
- **为什么阻断**：视觉是本题的半壁江山（"参考图 + 设计 token + 可运行成品"）；关键语义色错位（例如风鸦画成暗色、邮筒不是珊瑚色）意味着没有按视觉规格交付。
- **判定**：`E1`；`getImageData` 按 480×270 逻辑坐标采样 + HSV 分类。
- **典型反例**：弹簧画成蓝色；未亮检查灯也发光；移台与平台同色；风鸦太暗无法与背景区分。

## 闸门与一般项的关系

- 9 条闸门必须**全过**；任一为否则 `status="gate_failed"`，不进入"部分分"讨论。
- 其余 19 条（A3、A4、B1、B3、B4、B9、C1、C2、D1–D4、E2、E3、E4、F1、F2、F3、F4）为一般项；全过 → `resolved`（100/100），否则 `partial`。
- 复核时人工只看「反例」列与参考图观感，不改二值口径。
