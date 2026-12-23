# EAVES POST · 檐上邮差 — Visual Coding 题目任务书（解题者版）

> **题号** #9836 ｜ **场景** 平台跳跃（Platformer）· Visual Coding 网页游戏 ｜ **难度** 中等
> **交付形态** 零构建、零外网的静态网页游戏（`index.html` + 原生 CSS/ES Modules + 三份 JSON 数据）
> **配套材料** `materials/`（输入素材：参考图、数据、token、视觉规格、渲染脚本）、`task/feedback/`（三轮原始委托与反馈）
> **验收** `docs/RUBRIC.md`（28 条是/否判据）+ `docs/BLOCKING_CRITERIA.md`（9 条阻断闸门）；出题方验收器在 `verifier/`（正式发题时**不**随题面发放，仅 `task/` 与 `materials/` 给解题者）

---

## 0. 一句话任务

用原生 Web 技术实现一个可运行、可交互、可渲染的黄昏屋檐平台跳跃游戏 **EAVES POST（檐上邮差）**：固定 60 Hz / 2 子步的确定性平台物理 + 可变高度跳跃（点按/按住）、土狼时间、跳跃缓冲、单向雨棚、弹簧雨棚（+99px）、吊脚移台（载人）、松动瓦片（24 tick 开裂 / 180 tick 复位）、巡逻风鸦、检查灯、三封信/站、三颗心、三站一屏屋檐与 90 tick 过关间幕；桌面 1280×720 三栏、移动 390×844 触屏可玩，全部行为都能被机器判定。

本题是一道**数据采集 / 评测用的完整题目**，四部分齐全：**原始需求**（`task/feedback/round-1..3.md` + 本任务书 §4–§7）、**输入素材**（`materials/`）、**参考成品**（`solution/`，独立可复跑）、**验收 rubric**（`docs/RUBRIC.md` + `verifier/`）。解题者按本任务书实现自己的版本，验收器按 rubric 判分。

## 1. 背景与委托

「檐上邮局」想在馆内互动屏与官网放一款**打开就能玩、断网也能玩**的黄昏屋檐平台跳跃小游戏，同时把它作为内部「Visual Coding」评测样题：既要像认真做过美术的成品，也要**每个行为都能被机器判定**。他们分三轮给了反馈（见 `task/feedback/`）：

- **R1（原始委托）**：先要一个能跑、能跳、能掉下去、能到邮筒的平台跳跃：左右移动、按住跳更高、点按小跳、单向雨棚、三站屋檐、每站三封信、三颗心、检查灯、暂停/重开，固定步进、可复现、留好自动验收钩子。
- **R2（试玩反馈）**：太像走路模拟器——加弹簧雨棚上高台、吊脚移台、松瓦（踩 24 tick 开裂、180 tick 复位）、风鸦（撞到 -1 心并回到检查灯，45 tick 无敌）、土狼时间/跳跃缓冲；所有几何、物理、分值、计时**外置到 JSON**，不许写死。
- **R3（设计定稿与 QA）**：按参考图与 `design/tokens.json` 做视觉；桌面三栏 + 移动单列触屏；READY/PAUSED/LEVEL CLEAR/GAME OVER/ALL DELIVERED 五态遮罩、toast、进度条、信件追踪、BEST 持久化；给出精确 DOM/HUD/快照契约与独立 verifier。

最终验收口径以本任务书 §4–§7 为准；三轮反馈保留作为原始需求演进证据。

## 2. 交付物与运行契约

提交一个目录（下称**提交根**），至少包含：

| 路径 | 要求 |
| --- | --- |
| `index.html` | 唯一入口；静态 HTTP 服务下访问 `/index.html` 即可运行 |
| `styles.css` | 提交根的样式表；`A1` 闸门要求其存在且大于 5,000 字节 |
| `src/engine.js` | 规则引擎模块；`A1` 闸门要求其存在且大于 8,000 字节 |
| `src/render.js` | Canvas 渲染模块；`A1` 闸门要求其存在且大于 8,000 字节 |
| `src/main.js` | DOM/输入/存储/音频壳与 `window.__EAVES__` 钩子；`A1` 闸门要求其存在且大于 5,000 字节 |
| `README.md` | 构建与运行说明；`A1` 闸门要求其存在 |
| `data/levels.json` | **原样复制** `materials/data/levels.json`（JSON 语义必须完全一致，不得改动任何字段） |
| `data/config.json` | **原样复制** `materials/data/config.json` |
| `design/tokens.json` | **原样复制** `materials/design/tokens.json`；页面必须让它生效（§6.5） |
| 其余文件 | 可自定；不得使用打包器/转译器/框架运行时/第三方库 |

- **零构建**：没有 npm install / build 步骤；`python -m http.server 8000` 后访问 `http://127.0.0.1:8000/index.html` 即可。
- **零外网**：不得请求任何外部 URL（CDN、字体、图片、统计、API）；资源同源或内联；字体只用系统字体栈（参考 `design/tokens.json` 的 `font`）。
- **无第三方素材**：图形用 Canvas/CSS 自绘；不得引入未授权图片、字体或音效文件（参考解用 WebAudio 合成音效，无音频文件）。
- **浏览器**：以 Chromium（桌面 1280×720、移动 390×844）为准；`localStorage` 可写。
- **数据文件是唯一事实源**：几何、物理参数、分值、计时、存储键全部来自 `data/levels.json` + `data/config.json`；颜色/字体来自 `design/tokens.json`；验收会换数据重跑（§7.1），必须整体跟着变。
- **禁止作弊**：`snapshot()` 返回的状态必须与画布渲染、DOM 文本一致；不得为通过断言写死结果、跳帧或伪造事件。

## 3. 视觉规格

参考图在 `materials/reference/`（由参考解在 `?test=1` 下确定性渲染，哈希可复现；详见 `materials/render_reference.py`）：

| 参考图 | 视口 | 场景 |
| --- | --- | --- |
| `ref-01-idle.png` | 1280×720 | idle：READY 遮罩、0 分、三栏布局 |
| `ref-02-playing.png` | 1280×720 | 青瓦巷中段：300 分、2/3 信、检查灯亮、玩家在第三段屋檐 |
| `ref-03-spring.png` | 1280×720 | 雨棚街：弹簧弹起中、松瓦/风鸦/检查灯在位、100 分 |
| `ref-04-levelclear.png` | 1280×720 | LEVEL CLEAR：雨棚街 3/3 信、4.2s、+800、`PERFECT DELIVERY` toast |
| `ref-05-victory.png` | 1280×720 | ALL DELIVERED：3300 分、12.8s（示例局 766 tick；整轮参考计划 816 tick / 13.6s）、三项全勾 |
| `ref-06-mobile.png` | 390×844 @2x | 移动端单列：雨棚街弹起中、触屏 ◀ ▶ 跳 在首屏内 |

参考图是「终稿视觉目标」：实现不必逐像素复刻，但**布局同构、语义元素与配色、层级与质感**要一眼对得上。视觉 token 在 `materials/design/tokens.json`；文字规格见 `materials/design/VISUAL_SPEC.md`。

关键视觉约定（验收按 §7.3 在画布逻辑坐标采样）：
- 页面底色深紫墨（`ink #150F26` 系）；游戏区 480×270 逻辑坐标（x 0..480 左→右，y 0..270 上→下），`<canvas>` 内部像素 960×540。
- 天空：`night #241A3E` → 暮色紫红 → 珊瑚色地平线（约 y 170）→ `ink` 前景；星点、月亮（右上）、城镇剪影与暖色窗灯；第二站挂灯串与雨丝，第三站左侧钟楼。
- 青瓦屋檐（平台）：`panelAlt` 砖体 + 顶部 `amber` 瓦带（约 6px）+ 浅 `amberBright` 高光 + 砖缝 `line`；向下渐隐。
- 雨棚（单向）：`rose` 顶带 + 条纹棚面 + 吊绳；弹簧雨棚：`lime` 弹性垫 + `gold` 弹簧圈 + 向上小箭头；松瓦：`danger` 顶带 + 裂纹（开裂时转 `amberBright`）；吊脚移台：`teal` 顶带 + 两根吊绳 + `gold` 铆钉。
- 信件：`paper` 信封（14×10，上下轻浮）+ `amber` 折线 + `gold` 火漆；检查灯：未亮 `panelAlt` 圆灯，点亮 `gold` + 光晕；邮筒：`coral` 箱体 + `rose` 顶盖 + `gold` 投递口 + 信封 + 小旗；风鸦：`violet` 身体/头 + `gold` 喙 + 扇翅；邮差：`teal` 雨衣 + `paper` 脸 + `amber` 帽 + `rose` 围巾 + `amber` 挎包（14×18，脚底落在平台顶）。
- 桌面三栏：左 `.rail` 简报、中 `stage`（`stage-title` + 进度条 + 画布 + 遮罩/toast）、右 `sidebar`（三站屋檐、信件追踪、图例）；顶部 HUD，底部 footer。移动端隐藏 `.rail`，单列：HUD → 画布 → 触屏键 → 看板。

## 4. 功能需求（编号用于验收对照）

### R1 基础（原始委托）
- `R1-01` 画面：画布逻辑 **480×270**，`<canvas>` 内部 960×540；CSS 等比缩放（16:9）。
- `R1-02` 移动：`←`/`A`、`→`/`D`；跑动加速 `runAccel`、最高 `maxRun`；无输入时地面摩擦 `friction` / 空中 `airFriction` 减速到 0；空中加速 `airAccel`；x 限制在 `[0, 480-playerW]`。
- `R1-03` 跳跃：`Space`/`↑`/`W`。按下沿设置跳跃缓冲；在地面或土狼窗口内起跳 `vy = -jumpVel`，随后受 `gravity` 下落，`|vy| ≤ maxFall`；**按住更高**：松开时若仍上升且 `vy < -jumpCutVel`，截断到 `-jumpCutVel`；弹簧弹起不受截断。
- `R1-04` 土狼时间：离开平台的当 tick 记满 `coyoteTicks`（6），此后每 tick -1；`coyoteTicks > 0` 时允许起跳（离台后第 1..6 tick 内可跳，第 7 tick 起不可）。
- `R1-05` 跳跃缓冲：按下沿设 `jumpBufferTicks`（5，按下当 tick 不递减）；若在按下后 5 tick 内落地（含按下当 tick 落地），**落地当 tick 立即起跳**；否则缓冲过期；空中再按不会二段跳。
- `R1-06` 单向雨棚（`oneWays`）：只从上方落到顶面时碰撞（下落且脚底越过顶面），可从下方穿过；站在上面 `onGround` 且 `ground = 该 id`。
- `R1-07` 三站屋顶（`levels`）：每站 480×270 一屏；出生点 `spawn`、邮筒 `goal`（AABB）、3 封信 `letters`（中心点 + 命中盒 `[x-8, x+8] × [y-7, y+7]`）、检查灯 `checkpoints`（id + 重生点 `x,y`，触发盒 `[x-10, x+8]...` 见 §5.4）。
- `R1-08` 生命与重生：`startingHearts=3`；掉出 `deathY` 或被风鸦撞到 → `hearts-1`、`hurt` 事件；非零则重生到**最近点亮的检查灯**（否则出生点），`vx=vy=0`、`invulnTicks=invulnTicks`（45）、松瓦复位；归零 → `gameover`。重生保留得分/信件/检查灯/本关计时。
- `R1-09` 过关：玩家 AABB 与邮筒重叠 → 过关：`+clearBonus`，三封信全收再 `+perfectBonus`；进入 `levelclear`，`phaseTimer=intermissionTicks`（90）；倒计时结束自动进入下一站（`level_start`）或 `victory`。间幕期间按 `Enter`/`Space` 可跳过（不消耗 tick）。
- `R1-10` 暂停/重开：`P`/`Esc` 仅 `playing ↔ paused`；暂停时 tick/计时/物理/输入全部冻结；`R` 或 `restart()` 从头开始（保留 BEST）；`startGame()` 同理但事件为 `start`。
- `R1-11` 确定性：固定 60 Hz、每 tick 2 子步（`dt = 1/120 s`）；零随机数；同输入序列 → 同快照。
- `R1-12` 自动验收钩子：`window.__EAVES__` 与 `window.__EAVES_READY__`（§5.8）；`?test=1` 手动步进，不自动推进；非 test 模式按 60 Hz 实时推进（每帧最多追 4 tick）。

### R2 玩法扩展（试玩反馈）
- `R2-01` 弹簧雨棚（`springs`）：垫子贴在平台顶（`y+h = 平台顶`），**不是碰撞体**；玩家 `onGround` 且与垫子 AABB 重叠 → 弹起：`vy = -springVel`（430）、`onGround=false`、清空 `coyoteTicks`/`jumpBufferTicks`/跳跃截断，`spring` 事件（每 tick 只触发一次）。跑过/落到垫子上都会弹起。
- `R2-02` 吊脚移台（`moving`）：位置按 `timeTicks` 在 `A=(x,y)` 与 `B=(x+dx, y+dy)` 间三角波往返，周期 `periodTicks`；`t = tri(timeTicks/periodTicks)`；若玩家上一 tick `ground=该移台`，本 tick 物理前先施加「本 tick 位移 − 上一 tick 位移」；可载人、可跳离。
- `R2-03` 松瓦（`crumbles`）：`intact` 可站；玩家站在其上时 `timer+1`（`state=cracking`），不站则 `timer` 清零回 `intact`；`timer ≥ breakTicks`（24）→ `broken`、`respawnTimer=respawnTicks`（180）、`crumble` 事件；若玩家正站在上面 → 失去支撑（`onGround=false`、`ground=null`、`coyoteTicks=0`）。`broken` 期间每 tick `respawnTimer-1`，到 0 → `intact` + `crumble_restore` 事件。重生（hurt）时全部松瓦复位。
- `R2-04` 风鸦（`crows`）：在 `A=(ax,ay)` 与 `B=(bx,by)` 间按 `speed`（px/s）往返；位置由 `timeTicks` 决定：`leg = dist / (speed/tickHz)`，`u=timeTicks mod 2·leg`，`k = u≤leg ? u/leg : 2-u/leg`；AABB = 当前左上角 + `w×h`。`invulnTicks ≤ 0` 且玩家 AABB 与鸦 AABB 重叠 → `hurt('crow')`。
- `R2-05` 得分与 BEST：每封信 `+letterScore`（100，唯一、不计重复）；过关 `+clearBonus`（500）；三封全收过关再 `+perfectBonus`（300）；`score` 累计；`best = max(历史 best, score)`，任何加分后立即更新并落盘；低分/重开/读档不回退。
- `R2-06` 检查灯：玩家 AABB 与触发盒重叠 → 点亮（一次性），`checkpoint` 事件；重生优先取**数据顺序中最后一个**已点亮检查灯。
- `R2-07` 数据全外置：以上坐标、半径/宽高、速度、分值、计时、上限、阈值均在 `data/levels.json` / `data/config.json`；代码中不得写死（换数据会重跑，见 §7.1 `C1/C2`）。
- `R2-08` 三站差异：青瓦巷仅单向雨棚+检查灯；雨棚街加入弹簧、松瓦、风鸦与下层接檐（掉下松瓦不会直接死）；钟楼顶加入移台、两盏检查灯、弹簧/松瓦，无风鸦。

### R3 验收/体验（设计定稿与 QA）
- `R3-01` 视觉按 §3 与参考图；`design/tokens.json` 生效：`:root` 的 20 个 `--c-*` 变量（§6.5）必须等于 tokens 对应值；画布配色也读 tokens。
- `R3-02` 桌面 1280×720 三栏：`rail` 左、`stage` 中、`sidebar` 右；HUD 在上、footer 在下；整页无横/纵向溢出；画布 16:9 且完整在视口内、宽 ≥600px。
- `R3-03` 移动 390×844：单列、无横向溢出、画布宽 ≥300px、触屏区在画布下方且首屏可达（`touch-controls` 底 ≤844）；`sidebar`/`legend` 可见；`.rail` 隐藏；触屏左/右/跳可用（`pointerdown/up`，`touch-action:none`）；idle 时点「跳」开始。
- `R3-04` 五态遮罩：`idle` 标题 `READY`、`paused` `PAUSED`、`levelclear` `LEVEL CLEAR`、`gameover` `GAME OVER`、`victory` `ALL DELIVERED`；`playing` 隐藏；`overlay-detail` 精确文案见 §6.3。
- `R3-05` toast：`letter` → `LETTER n/total`；`checkpoint` → `CHECKPOINT SET`；`hurt`（重生）→ `FELL · -1 HEART` / `CROW! · -1 HEART`；`clear` → `PERFECT DELIVERY`（三信齐）/ `ROOF CLEARED`；持续 `toastTicks`（90）个推进 tick 后隐藏；`gameover`/`victory` 时清空。
- `R3-06` 文本对比度：tokens 关键色与面板/正文达 WCAG AA（≥4.5:1），正文对 `ink` ≥7:1；真实计算样式同样达标。
- `R3-07` 减弱动效与可访问性：`prefers-reduced-motion: reduce` 时 `<html data-motion="reduced">`、`.scanlines` 隐藏、CSS 动画/过渡关闭；正常为 `data-motion="full"`；`btn-pause`/`btn-restart`/`btn-sound`/`board`/`progress-meter`/`touch-*` 带 `aria-label`；`progress-meter` 带 `role="meter"`；按钮可聚焦且聚焦后 Enter/Space 可触发。
- `R3-08` 音效（参考解）：WebAudio 合成（无音频文件）；`btn-sound`/`M` 切换并持久化 `localStorage["eavesPost.sound"]`（`"0"` 关 / `"1"` 开），`aria-pressed` 同步，刷新恢复。
- `R3-09` BEST：`localStorage["eavesPost.best"]`；任意加分即写入；刷新后 `snapshot.best` 与 `hud-best` 恢复；低分结局不回退；重开保留。
- `R3-10` 可测性：`window.__EAVES__` 契约（§5.8）、30 个 `data-testid`（§6.1）、`?test=1` 手动步进。

## 5. 确定性规则规格（与 oracle / verifier 逐字段对齐）

### 5.1 数据文件

`data/config.json`（完整数值即基准，**原样携带**）：

```jsonc
{
  "version": "1.0", "title": "EAVES POST", "subtitle": "檐上邮差", "tickHz": 60,
  "physics": {
    "gravity": 900, "maxFall": 520,
    "runAccel": 900, "airAccel": 600, "friction": 1200, "airFriction": 200,
    "maxRun": 132, "jumpVel": 280, "jumpCutVel": 120,
    "coyoteTicks": 6, "jumpBufferTicks": 5,
    "playerW": 14, "playerH": 18, "substeps": 2, "deathY": 300, "springVel": 430
  },
  "rules": {
    "startingHearts": 3, "invulnTicks": 45,
    "letterScore": 100, "clearBonus": 500, "perfectBonus": 300,
    "intermissionTicks": 90, "toastTicks": 90,
    "crumble": { "breakTicks": 24, "respawnTicks": 180 }
  },
  "storage": { "bestKey": "eavesPost.best", "soundKey": "eavesPost.sound" }
}
```

`data/levels.json`：`{version, board:{w:480,h:270}, levels:[3]}`；每站字段：
`id, name, nameEn, tagline, spawn:{x,y}, goal:{id,x,y,w,h}, letters:[{id,x,y}], checkpoints:[{id,x,y}]`（`x,y` 为重生时玩家左上角，必须落在平台上）、`platforms/oneWays/moving/springs/crumbles:[{id,x,y,w,h}]`、`moving` 另有 `dx,dy,periodTicks`、`crows:[{id,ax,ay,bx,by,w,h,speed}]`。完整数值见 `materials/data/levels.json`。

`design/tokens.json`：`font`、`fontMono`、`radius`、`color`（20 键：`ink, night, panel, panelAlt, surface, line, lineBright, text, muted, amber, amberBright, coral, rose, teal, tealDim, lime, violet, paper, danger, gold`）。页面启动时写入 `:root` 的 `--c-<key>`（§6.5）。

### 5.2 一 tick 的精确顺序

`tickOnce()` 仅 `playing`/`levelclear` 推进；`idle`/`paused`/`gameover`/`victory` 返回 0（不递增 `tick`）。

1. `tick += 1`。
2. 若 `phase === levelclear`：toast 计时 -1（归零清空）；`phaseTimer -= 1`；到 0 → `advanceLevel()`；返回 1。
3. `phase === playing`：`timeTicks += 1`；`totalTimeTicks += 1`；toast 计时 -1（归零清空）。
4. **移台携带**：若 `player.ground` 是 `moving` 的 id：`player.x += movedX(timeTicks) − movedX(timeTicks-1)`，`y` 同理。
5. **起跳**：若 `jumpBufferTicks > 0` 且（`onGround` 或 `coyoteTicks > 0`）：`vy = -jumpVel`；`onGround=false`；`ground=null`；`coyoteTicks=0`；`jumpBufferTicks=0`；`jumpCutActive=true`；`jump` 事件 `{tick,x,y,vy:-jumpVel}`。
6. **水平**：`dir = right - left`；`accel = onGround ? (dir ? runAccel : friction) : (dir ? airAccel : airFriction)`；向 `dir*maxRun` 逼近（无输入时向 0 逼近），不越过目标。
7. **竖直**：若 `jumpCutActive && !input.jump && vy < -jumpCutVel` → `vy = -jumpCutVel`；`vy += gravity/60`；`vy = min(vy, maxFall)`；`vy ≥ 0` → `jumpCutActive = false`。
8. **积分**：`groundedAtStart = onGround`；`onGround=false; ground=null`；执行 `substeps`（2）次子步（`dt = 1/(tickHz·substeps)`）：
   - X：`x += vx·dt`；与 `solids`（`platforms` + 当前时刻 `moving` + 未碎 `crumbles`）重叠则推出（右移贴左、左移贴右）并 `vx=0`；`x` 夹到 `[0, board.w-playerW]`。
   - Y：`prevBottom = y+playerH`；`y += vy·dt`；对 `solids`：重叠且（`vy ≥ 0` 且 `prevBottom ≤ s.y+0.01`）→ 落在顶面（`y=s.y-playerH, vy=0, onGround=true, ground=s.id`）；`vy < 0` → 撞头（`y=s.y+s.h, vy=0`）；其它重叠 → 贴顶落定。随后对 `oneWays`：`vy ≥ 0`、`prevBottom ≤ o.y+0.01`、`newBottom ≥ o.y` 且重叠 → 落在顶上（`y=o.y-playerH, vy=0, onGround=true, ground=o.id`）。
   - 每个子步结束时，若仍 `!onGround && vy ≥ 0`：做**静置接触探测**——脚底 `y+playerH` 与某个 solid/oneway 顶面差 ≤0.01 且 x 重叠 → `onGround=true, ground=id, vy=0`（保证站在边缘/刚落地后不会因无穿透而失去接地）。
   - 弹簧垫**不在** `oneWays`/`solids` 中，不参与碰撞。
9. **落地缓冲跳**：若 `jumpBufferTicks > 0 && onGround` → 立即执行第 5 步的起跳（事件记在本 tick；`vy=-jumpVel`、`jumpCutActive=true`、缓冲清零）。
10. **计时**：若 `onGround || groundedAtStart` → `coyoteTicks = coyoteTicks(config)`；否则 `coyoteTicks = max(0, coyoteTicks-1)`。若 `jumpBufferTicks > 0` 且本 tick 不是按下沿 tick → `jumpBufferTicks -= 1`（按下沿 tick 不递减）；清除「按下沿」标记。
11. **弹簧**：若 `onGround` 且与任一 `springs` 的 AABB（`x,y,w,h`，`y` 为垫顶、`y+h` 为平台顶）重叠 → `vy = -springVel`；`onGround=false`；`ground=null`；`coyoteTicks=0`；`jumpBufferTicks=0`；`jumpCutActive=false`；`spring` 事件 `{tick,id,x,y,vy:-springVel}`；每 tick 最多一次。
12. **松瓦**：对每块 `c`：
    - `broken`：`respawnTimer -= 1`；到 0 → `intact, timer=0`，`crumble_restore` 事件 `{tick,id}`。
    - 否则若 `onGround && ground === c.id`：`timer += 1; state='cracking'`；若 `timer ≥ breakTicks` → `state='broken', timer=0, respawnTimer=respawnTicks`，`crumble` 事件；若玩家仍以它为 ground → `onGround=false, ground=null, coyoteTicks=0`。
    - 否则若 `state==='cracking'`：`state='intact', timer=0`（离开即清进度）。
13. **信件**：按数据顺序遍历未收集信件；玩家 AABB 与 `[x-8, x+8] × [y-7, y+7]` 重叠 → 收集：`letters` 按数据顺序重排；`score += letterScore`；`best = max(best, score)`；toast `LETTER {count}/{total}`；`letter` 事件 `{tick,id,count,total,score,best}`。
14. **检查灯**：按数据顺序遍历未点亮灯；玩家 AABB 与 `[cp.x-10, cp.y-8, 34, 30]` 重叠 → 点亮；`checkpoints` 按数据顺序重排；toast `CHECKPOINT SET`；`checkpoint` 事件 `{tick,id,checkpoints}`。
15. **过关**：玩家 AABB 与 `goal` 重叠 → `clearLevel()`，返回 1。
16. **风鸦**：`invulnTicks ≤ 0` 时，若玩家 AABB 与任一鸦当前 AABB 重叠 → `hurt('crow')`，返回 1。
17. **掉落**：`player.y > deathY` → `hurt('fall')`，返回 1。
18. **无敌预算**：若 `invulnTicks > 0` → `invulnTicks -= 1`。
19. 返回 1。

`hurt(reason)`：`hearts = max(0, hearts-1)`；`hurt` 事件 `{tick,reason,hearts,x,y}`（`x,y` 为受伤瞬间玩家左上角）；若 `hearts === 0` → `phase='gameover'`、toast 清空、输入清空、`vx=vy=0`、`game_over` 事件 `{tick,reason,score,best}`、返回；否则：重生点 = 数据顺序最后一个已点亮检查灯（无则 `spawn`）；玩家置于该点、`vx=vy=0`、`onGround=false`、清空 coyote/缓冲/截断、`invulnTicks=invulnTicks(config)`、输入清空、松瓦全部复位、静置接触探测；toast = `FELL · -1 HEART` / `CROW! · -1 HEART`；`respawn` 事件 `{tick,reason,x,y,checkpoint}`。

`clearLevel()`：`allLetters = letters.length === 该站信数`；`perfectBonus = allLetters ? perfectBonus(config) : 0`；`bonus = clearBonus + perfectBonus`；`score += bonus`；`best = max(best, score)`；`phase='levelclear'`；`phaseTimer = intermissionTicks`；输入清空；`vx=vy=0`；`lastClear = {level, name, letters, totalLetters, allLetters, timeTicks, bonus}`；toast = `PERFECT DELIVERY` / `ROOF CLEARED`；`clear` 事件 `{tick,level,letters,totalLetters,allLetters,timeTicks,clearBonus,perfectBonus,bonus,score,best}`。

`advanceLevel()`：若还有下一站 → `loadLevel(index+1)`、`phase='playing'`、`level_start` 事件 `{tick,level,index}`；否则 `phase='victory'`、toast 清空、`victory` 事件 `{tick,score,best,timeTicks: totalTimeTicks}`。

`loadLevel(i)`：`levelIndex=i`；`timeTicks=0`；`phaseTimer=0`；`letters=[]`；`checkpoints=[]`；松瓦全部 `intact`；toast 清空；输入清空；玩家到 `spawn`、`vx=vy=0`、`invulnTicks=0`、`coyoteTicks` 由静置接触探测置满、缓冲/截断清零。

### 5.3 动作与相位

- `startGame()`：重置整轮（`tick=0, timeTicks=0, totalTimeTicks=0, score=0, hearts=startingHearts`；**保留 best**），加载第 0 站，`phase='playing'`，事件日志重置为 `[{tick:0,type:'start'}]`，toast 清空。
- `restart()`：同 `startGame()`，首事件 `restart`。
- `setPaused(true)`：仅 `playing → paused`（`pausedFrom='playing'`、输入清空、`pause` 事件 `{tick,from:'playing'}`）；`setPaused(false)`：仅 `paused → playing`（`resume` 事件 `{tick,phase:'playing'}`）；其它返回 false。
- `press(action)`（大小写不敏感）：
  - `left`/`right`：仅 `playing` 接受（置输入 true）；否则 false。
  - `jump`：`idle`/`gameover`/`victory` → `startGame()`；`paused` → 恢复；`levelclear` → 跳过间幕（`advanceLevel()`）；`playing` → 若 `input.jump` 原为 false：`input.jump=true`、`jumpBufferTicks=jumpBufferTicks(config)`、记「按下沿」；返回 true。
  - `start`：`idle`/`gameover`/`victory` → `startGame()`；`paused` → 恢复；`levelclear` → 跳过间幕；`playing` → false。
  - `pause`：`playing ↔ paused` 切换；其它 false。
  - `restart`：等价 `restart()`；永远 true。
  - `sound`：由 DOM 壳处理（§6.4），切换音效并同步 `snapshot.soundOn`。
  - 其它动作：false。
- `release(action)`：`left`/`right`/`jump` 置 false，返回「此前是否为 true」；其它 false。
- `stepTicks(n)`：仅 `?test=1` 生效；循环调用 `tickOnce()`，遇到返回 0 即停；返回实际推进数（0..n）；非 test 模式恒返回 0。每 tick 后必须同步画布/DOM。
- 非 test 模式：`requestAnimationFrame` 实时推进，按 `1000/tickHz` 累加、每帧最多 4 tick；暂停/结束不推进。

### 5.4 关键边界（验收直接断言）

- **跳跃**：空场景 `loadScenario({level:0})` 后按跳：`jump` 事件 tick=1、`vy=-280`；第 1 tick 末 `vy=-265`、`y=202-265/60`；满跳（按住 40+ tick）最高点比起点高 40–42px；点按（按 1 tick 即松）高 10–13px；松手当 tick `vy` 被截到 `-120`；空中再按不出第二跳。
- **土狼**：走下屋檐当 tick `coyoteTicks=6`；之后第 5 tick 末为 1（此时按跳，下一 tick 成功，`vy=-265`）；第 6 tick 末为 0（按跳失败）。
- **缓冲**：从 `(190,150,vy=300)` 落到雨棚街 p2（tick 9 落地）；tick 4 按跳 → tick 9 同 tick 起跳（`vy=-280`、`y=202`、`onGround=false`）；tick 3 按跳 → 缓冲过期，tick 9 仍站在 `y=202`。等价：落地 tick 与按下 tick 之差 ≤5 生效。
- **弹簧**：`loadScenario({level:1, player:{x:200,y:207}})`（站在 p2 上、与 s1 重叠）1 tick 后 `spring` 事件、`vy=-430`、`y=207`、`onGround=false`；再 1 tick `vy=-415`（未截断）；最高点上升 97.5–101px。
- **松瓦**：`loadScenario({level:1, player:{x:335,y:114}})`：tick 23 `state='cracking', timer=23`；tick 24 `broken, respawnTimer=180`、`crumble` 事件、玩家失去支撑；tick 204 `intact` + `crumble_restore`（玩家落到 p5 顶 `y=222`）。带 `checkpoints:['cp1']` 时，走到下层接檐边缘掉下 → 39 tick 后（约 tick 84）`hurt`+`respawn` 到 `(392,114)`，松瓦复位。
- **移台**：`loadScenario({level:2, player:{x:150,y:198}, timeTicks:0})`：tick 90 `x≈202`，tick 110 `x≈190.444`，tick 180 `x≈150`，全程 `ground='m1'`；tick 50 按跳 → tick 51 `jump` 事件、离开移台。
- **受伤**：`loadScenario({level:0, player:{x:130,y:210}})` 第 27 tick 触发 `hurt('fall')` + `respawn`（无灯 → `(24,202)`；有 `cp1` → `(288,172)`）；`hearts=2`、`invulnTicks=45`。
- **风鸦**：`loadScenario({level:1, timeTicks:0, player:{x:398,y:114}})` 第 1 tick：先点亮 `cp1`（触发盒与玩家重叠），再 `hurt('crow')`、`respawn` 到 `(392,114)`；`hearts=2`、`invulnTicks=45`。`invulnTicks:10` 时前 10 tick 不受伤，第 11 tick 受伤。
- **gameover**：`hearts:1` 的上述风鸦场景第 1 tick → `hurt(hearts=0)` + `game_over`；`hearts:1, score:1200` 的掉落场景第 27 tick → `game_over(score=1200,best=max(历史 best,1200))`。
- **过关**：`loadScenario({level:0, score:100, letters:['L1'], player:{x:435,y:142}, timeTicks:50})` 第 1 tick：`clear`（`letters=1, allLetters=false, clearBonus=500, perfectBonus=0, bonus=500, score=600, timeTicks=51`）、`phase='levelclear'`、`phaseTimer=90`、`toast={'ROOF CLEARED',90}`、`progress=100`。`level:1, score:300, letters:['L1','L2','L3'], player:{x:442,y:114}, timeTicks:252` 第 1 tick：`perfectBonus=300, bonus=800, score=1100, timeTicks=253, toast='PERFECT DELIVERY'`。
- **间幕**：过关后 89 tick 仍 `levelclear`（`phaseTimer=1`、`timeTicks` 冻结在过关时刻）；第 90 tick `advanceLevel`：下一站 `playing`、`timeTicks=0`、`totalTimeTicks` 累加、`level_start` 事件；`press('start')`/`press('jump')` 在 `levelclear` 直接跳过（tick 不变、不产生 `jump`）。
- **胜利**：`loadScenario({level:2, score:2500, letters:['L1','L2','L3'], checkpoints:['cp1','cp2'], player:{x:430,y:100}, timeTicks:360, totalTimeTicks:760})`，按住右 6 tick 过关（`timeTicks=366, totalTimeTicks=766`），再过 90 tick → `victory`（`score=3300, best=3300, timeTicks=766`）；`victory` 后 `stepTicks` 恒 0；`press('start')` 开新轮（`score=0, best=3300`）。
- **整轮**：`startGame()` + 参考输入计划（§7.1 / `verifier/scenarios.py`）共 **1086 tick** 到 `victory`：`score=3300`、`totalTimeTicks=816`、`hearts=3`、三站全 3 信；`clear` 时刻 `231/210/375`；事件计数 `letter=9, checkpoint=4, spring=2, jump=10, clear=3, level_start=2, victory=1, hurt=0`。
- **BEST**：`loadScenario({score:500})` → `best=500`；`loadScenario({score:200})` → `best` 仍 500；`loadScenario({score:500, player:{x:143,y:186}})` 收信 → `score=600, best=600`；`startGame()`/`restart()` 保留 best。

### 5.5 事件日志

`events` 为自最近一次 `startGame`/`restart`/`loadScenario` 起的完整事件数组（上限 ≥4000），事件对象含 `tick, type` 及下列字段：
`start` / `restart`（`tick=0`）；`scenario`（`level`）；`jump`（`x,y,vy`）；`spring`（`id,x,y,vy`）；`letter`（`id,count,total,score,best`）；`checkpoint`（`id,checkpoints`）；`crumble`/`crumble_restore`（`id`）；`hurt`（`reason,hearts,x,y`）；`respawn`（`reason,x,y,checkpoint`）；`game_over`（`reason,score,best`）；`clear`（`level,letters,totalLetters,allLetters,timeTicks,clearBonus,perfectBonus,bonus,score,best`）；`level_start`（`level,index`）；`victory`（`score,best,timeTicks`）；`pause`（`from`）；`resume`（`phase`）；`idle`（初始快照）。

### 5.6 `lastClear` 与 `progress`

- `lastClear`：`null` 或 `{level, name, letters, totalLetters, allLetters, timeTicks, bonus}`；`startGame`/`restart`/`loadScenario` 清空；`clear` 时写入；跨站保留到下一轮开始。
- `progress`：`phase ∈ {levelclear, victory}` → 100；否则 `round(clamp((player.x - spawn.x) / (goal.x - spawn.x), 0, 1) × 100)`。
- `pausedFrom`：`paused` 时为 `'playing'`，其余 `null`；`phaseTimer`：仅 `levelclear` 时非 0（剩余间幕 tick），其余 0。

### 5.7 `snapshot()` 契约

`window.__EAVES__.snapshot()` 返回纯 JSON 对象（任何相位可调用），字段与类型（**30 个**）：

| 字段 | 类型 / 取值 |
| --- | --- |
| `version` | `"1.0"` |
| `tick` | int；推进的逻辑 tick 数（`idle=0`） |
| `timeTicks` | int；本关已推进 tick（过关后冻结；新关清零） |
| `totalTimeTicks` | int；本次运行累计推进 tick（新关不清零；重开清零） |
| `phase` | `"idle" \| "playing" \| "paused" \| "levelclear" \| "gameover" \| "victory"` |
| `pausedFrom` | `null \| "playing"` |
| `levelIndex` | int（0..2） |
| `levelCount` | int（3） |
| `levelId` | `"tile-lane" \| "awning-row" \| "clock-roof"` |
| `levelName` | `"青瓦巷" \| "雨棚街" \| "钟楼顶"` |
| `score` / `best` | int；`best = max(历史 best, score)` |
| `hearts` / `maxHearts` | int；`maxHearts = startingHearts` |
| `letters` | 已收集信件 id 数组，按数据顺序 |
| `totalLetters` | int（3） |
| `checkpoints` | 已点亮检查灯 id 数组，按数据顺序 |
| `checkpoint` | 最后一个已点亮检查灯 id 或 `null` |
| `player` | `{x,y,vx,vy,onGround,ground,coyoteTicks,jumpBufferTicks,invulnTicks}`；`ground` 为平台/单向棚/移台/松瓦 id 或 `null` |
| `input` | `{left,right,jump}` 当前按住状态 |
| `goal` | `{x,y,w,h}` 当前站邮筒 |
| `progress` | int 0..100（§5.6） |
| `phaseTimer` | int；`levelclear` 剩余间幕 tick，其余 0 |
| `crumbles` | `[{id, state:"intact"\|"cracking"\|"broken", timer, respawnTimer}]`（按数据顺序） |
| `crows` | `[{id,x,y,w,h}]` 当前风鸦 AABB（按数据顺序） |
| `toast` | `{text,ticks}`；`ticks=0` 时 `text=""` |
| `lastClear` | `null` 或 `{level,name,letters,totalLetters,allLetters,timeTicks,bonus}` |
| `lastEvent` | `null` 或最近事件类型 |
| `events` | 完整事件日志（见 §5.5） |
| `soundOn` | bool（DOM 壳附加；`localStorage` 恢复） |

### 5.8 调试钩子（必须实现）

```js
window.__EAVES_READY__ = true;              // 数据/tokens 加载、钩子挂好、首帧渲染后置 true
window.__EAVES__ = {
  version: "1.0",
  snapshot(): Snapshot,                     // 任意相位；返回副本
  stepTicks(n): number,                     // 仅 ?test=1 生效；推进最多 n 个 tick，返回实际推进数
  press(action): boolean,                   // left|right|jump|start|pause|restart|sound
  release(action): boolean,                 // left|right|jump
  startGame(): Snapshot,                    // 重置并立即 playing；保留 best；事件 start
  restart(): Snapshot,                      // 同上；事件 restart
  loadScenario(sc): Snapshot,               // 见下；保留 best
  setPaused(on): boolean,                   // playing <-> paused
};
```

`loadScenario(sc)`（验收大量使用；所有字段可省）：
- `level`：站索引（0..2）或关卡 id；缺省当前站。`phase`：`"playing"`（默认）或 `"paused"`。`tick`/`timeTicks`/`totalTimeTicks`（缺省 `totalTimeTicks = timeTicks`）、`score`、`hearts`（缺省 `startingHearts`）、`letters`（id 数组，按数据顺序）、`checkpoints`（id 数组）、`invulnTicks`、`player:{x,y,vx,vy}`。
- 重置：加载该站（全部松瓦 `intact`、信件/检查灯按参数、toast 清空、输入清空、事件日志清空、`lastClear` 清空）、玩家置于 `player` 或 `spawn`；`score > best` 时 `best = score`；`phase='playing'` 时做静置接触探测；发 `scenario` 事件 `{tick,type:'scenario',level}`；`lastEvent='scenario'`。
- 例：`loadScenario({level:1, player:{x:335,y:114}})` → 玩家站在松瓦 c1 上；`loadScenario({level:2, player:{x:150,y:198}, timeTicks:0})` → 站在移台 m1 上；`loadScenario({level:0, letters:['L1'], player:{x:292,y:140}})` → 已收 L1，落向 L2。

## 6. DOM / HUD / 响应式契约

### 6.1 `data-testid` 清单（30 个，全部必须存在且唯一）

`app, hud, hud-score, hud-level, hud-time, hud-letters, hud-hearts, hud-best, progress-meter, stage, stage-title, board, rail, sidebar, level-list, letter-tracker, legend, overlay, overlay-kicker, overlay-title, overlay-detail, btn-start, btn-pause, btn-restart, btn-sound, toast, touch-controls, touch-left, touch-right, touch-jump`

- `board` 必须是 `<canvas>`，内部 960×540（480×270 ×2）；`.board-wrap` 包住画布 + `.scanlines` + `toast` + `overlay`。
- 桌面 1280×720 可见：`app, hud, hud-score, hud-level, hud-time, hud-letters, hud-hearts, hud-best, progress-meter, stage, stage-title, board, rail, sidebar, level-list, letter-tracker, legend, overlay, overlay-kicker, overlay-title, overlay-detail, btn-start, btn-pause, btn-restart, btn-sound`；`touch-*` 隐藏；初始 `toast` 隐藏。
- 移动 390×844 可见：全部 HUD、`stage`、`board`、`stage-title`、`sidebar`、`level-list`、`letter-tracker`、`legend`、`overlay*`、四个按钮、`touch-controls` 及 `touch-left`/`touch-right`/`touch-jump`；`.rail` 隐藏。
- 另需类名（不要求 testid）：`.rail`、`.sidebar`、`.overlay-card`、`.scanlines`（`data-motion="reduced"` 时 `display:none`）。`<html>` 带 `data-motion="full|reduced"`。

### 6.2 HUD 文本格式（按 `textContent` 精确匹配）

| testid | 格式 | 例 |
| --- | --- | --- |
| `hud-score` | 6 位零填充十进制（只含数字；≥1,000,000 不截断） | `001100` |
| `hud-best` | 同上 | `003300` |
| `hud-level` | `${levelIndex+1}/${levelCount}` | `2/3` |
| `hud-time` | `${(timeTicks/60).toFixed(1)}s` | `4.2s` |
| `hud-letters` | `${已收}/${该站信数}` | `2/3` |
| `hud-hearts` | `hearts` 个 `♥` + `maxHearts-hearts` 个 `♡`；`data-hearts="${hearts}"` | `♥♥♡`（`data-hearts="2"`） |
| `hud-seed` | 无（本题无随机种子） | — |
| `progress-meter` | `data-value="${progress}"`、`aria-valuenow="${progress}"`；内部 `.progress-fill` 宽 = `progress%` | `data-value="65"` |
| `stage-title` | `${name} · ${nameEn}` | `青瓦巷 · TILE LANE` |

`progress-meter` 带 `role="meter"`、`aria-label`；HUD 在每次状态变化（操作、tick、`loadScenario`、`setPaused` 等）后同步刷新。

### 6.3 遮罩 / 提示 / 文案

- `overlay`：`playing` 隐藏；`idle/paused/levelclear/gameover/victory` 可见。
- `overlay-title`：`READY` / `PAUSED` / `LEVEL CLEAR` / `GAME OVER` / `ALL DELIVERED`。
- `overlay-kicker`：`EAVES POST // STANDBY` / `EAVES POST // HOLD` / `EAVES POST // ROOF CLEAR` / `EAVES POST // LOST` / `EAVES POST // COMPLETE`。
- `overlay-detail` 精确文本：
  - idle：`三张屋檐、九封急信、三次心跳。按 Enter 开始投递。`
  - paused：`投递暂停 · 按 P 或 Enter 继续`
  - levelclear：`${lastClear.name} · LETTERS ${letters}/${totalLetters} · TIME ${(timeTicks/60).toFixed(1)}s · +${bonus}`（例：`雨棚街 · LETTERS 3/3 · TIME 4.2s · +800`）
  - gameover：`SCORE ${score} · BEST ${best}`（例：`SCORE 1200 · BEST 1600`）
  - victory：`SCORE ${score} · TIME ${(totalTimeTicks/60).toFixed(1)}s · BEST ${best}`（例：`SCORE 3300 · TIME 12.8s · BEST 3300`；整轮参考计划 816 tick 时为 13.6s）
- `btn-start`：`开始投递`（idle）/ `继续投递`（paused）/ `下一站`（levelclear）/ `再来一次`（gameover）/ `再送一轮`（victory）；点击等价 `press('start')`。
- `btn-pause`：`playing` 显示 `❚❚`、`aria-label="暂停"`；`paused` 显示 `▶`、`aria-label="继续"`；点击等价 `press('pause')`。
- `btn-restart`：`aria-label="重新开始"`；点击 `press('restart')`。`btn-sound`：`aria-pressed="true|false"`、`data-sound="on|off"`、`aria-label="音效开关"`；点击切换。
- `toast`：`snapshot.toast.text` 非空且 `ticks>0` 时可见并显示同文本；否则隐藏；`data-ticks` 同步。
- `level-list`：3 个 `.level-row`（`data-level` = 关卡 id；`data-state` = `current|done|todo`；对应 `.is-current`/`.is-done`；含 `.lv-state` 文本 `▶`/`✓`/`·`）。`is-current`：`i === levelIndex && phase !== 'victory'`；`is-done`：`i < levelIndex || phase === 'victory'`。
- `letter-tracker`：`data-level`、`data-count`、`data-total`；内含 3 个 `.stamp[data-letter=L1|L2|L3]`，已收加 `.is-stamped`。

### 6.4 输入绑定

- 键盘（`keydown`/`keyup`，忽略 `e.repeat` 对一次性动作的重复；方向键/空格阻止页面滚动）：`ArrowLeft`/`A` = 左，`ArrowRight`/`D` = 右，`Space`/`ArrowUp`/`W` = 跳，`Enter` = start，`P`/`Escape` = pause，`R` = restart，`M` = sound；`keyup` 释放左/右/跳；窗口失焦释放全部按住键。
- 触屏：`touch-left`/`touch-right` 的 `pointerdown` → 按住左/右，`pointerup`/`pointercancel`/`pointerleave` → 松开；`touch-jump` 的 `pointerdown` → 跳（idle/gameover/victory 时开始；paused 时继续；playing 时起跳/缓冲），`pointerup` → 松开；区域 `touch-action: none`。
- 按钮：`btn-start`/`btn-pause`/`btn-restart`/`btn-sound` 点击分别等价 `press('start')`/`press('pause')`/`press('restart')`/切换音效；按钮可 Tab 聚焦，Enter/Space 可触发（`<button>` 原生行为即可）。
- 音频：参考解用 WebAudio 合成提示音（跳/弹簧/收信/检查灯/受伤/过关/胜利/失败），无音频文件；`?test=1` 不发声；`soundOn` 参与 `snapshot.soundOn`。

### 6.5 Token 生效

`:root` 的 20 个 CSS 自定义属性（计算值，大小写不敏感）必须等于 `design/tokens.json` 的 `color`：
`--c-ink, --c-night, --c-panel, --c-panelAlt, --c-surface, --c-line, --c-lineBright, --c-text, --c-muted, --c-amber, --c-amberBright, --c-coral, --c-rose, --c-teal, --c-tealDim, --c-lime, --c-violet, --c-paper, --c-danger, --c-gold`。
另设 `--font-ui`（= `font`）与 `--font-mono`（= `fontMono`）。启动时 `fetch('design/tokens.json')` 后写入；`C2` 会替换 tokens 后重跑（必须真正读取）。字体只用系统字体栈，不加载外部字体。

## 7. 验收方式

### 7.1 独立 verifier（出题方/复核方使用）

```bash
python verifier/run_verifier.py --submission solution --out evidence/verifier-reference.json
```

- 28 项加权检查、共 100 分；**9 项阻断闸门**（`A1, A2, B2, B5, B6, B7, B8, B10, E1`）。任一闸门失败 → `status="gate_failed"`；无闸门失败但有一般项失败 → `partial`；28 项全过 → `resolved`（100/100）。
- 驱动方式：headless Chromium 打开提交根，经 `window.__EAVES__` 走真实规则路径；视觉用 `canvas.getContext('2d').getImageData` 按 480×270 逻辑坐标采样；不 import 参考解代码。
- `B10`：`verifier/oracle.py`（独立 Python 规则账本，不共享参考解代码）对 10 条场景（掉落/检查灯、信件、风鸦、风鸦末心、部分过关+自动下一站、完美过关+胜利、完美过关+间幕、重开、暂停、1086 tick 整轮）的事件流与终态逐字段对拍；再加两新页面同输入快照一致、重开重放一致。
- `B2`：整轮 1086 tick 每 tick 检查有限数/速度上限/边界/不嵌入实体/接地支撑一致/不穿地。
- `C1/C2`：把提交复制到临时目录，替换 `data/config.json`（`config_alt.json`：`maxRun 150`、`jumpVel 320/gravity 800`、`springVel 480`、`startingHearts 2`、`invulnTicks 20`、`letterScore 250`、`clearBonus 700`、`perfectBonus 450`、`intermissionTicks 30`、`toastTicks 40`、`crumble 12/60`、`coyoteTicks 3`、`jumpBufferTicks 2`）或 `data/levels.json` + `design/tokens.json`（新布局 + 新配色）后再跑；分值、窗口、物理、坐标、配色必须整体跟随。
- 参考解实测 **100/100 · resolved**；10 个变异体（`verifier/mutants/apply_mutants.py`）逐条被指定检查判否。详见 `verifier/README.md`、`evidence/`。

### 7.2 Rubric

见 `docs/RUBRIC.md`：28 条全部是/否，维度权重 视觉 17 / 功能 53 / 定量 16 / 合规 14，每条给出达标（是）/不达标（否）条件、自动检查 id 与反例；闸门见 `docs/BLOCKING_CRITERIA.md`。

### 7.3 画布采样口径（视觉配色自动判定）

验收在 `?test=1`、`deviceScaleFactor=1` 下读取画布像素：逻辑坐标 `(x, y)` → 像素 `(round(x × canvas.width / 480), round(y × canvas.height / 270))`；HSV 分类：

- `dark`：V < 0.30；`amber`：H 25–37，S ≥ 0.45，V ≥ 0.60；`gold`：H 38–48，S ≥ 0.45，V ≥ 0.65；`coral`：H 5–20，S ≥ 0.45，V ≥ 0.60；`rose`：H 330–349，S ≥ 0.45，V ≥ 0.65；`danger`：H ≥ 350 或 H ≤ 3，S ≥ 0.50，V ≥ 0.65；`teal`：H 160–190，S ≥ 0.35，V ≥ 0.50；`lime`：H 65–105，S ≥ 0.40，V ≥ 0.70；`violet`：H 245–275，S ≥ 0.25，V ≥ 0.70；`paper`：S ≤ 0.24，V ≥ 0.88。

参考场景（`loadScenario` 后立刻采样；画布在 `playing` 无遮罩）：
- 青瓦巷 `{level:0}`：天空 `(10,8)` → dark；p1 顶带 `(20,223)` → amber；信 L1 `(138,189)` → paper；玩家 `(player.x+7, player.y+11)` → teal；邮筒 `(goal.x+11, goal.y+15)` → coral；未亮检查灯 `(295,178)` → 非 gold。`{level:0, checkpoints:["cp1"]}`：`(295,178)` → gold；信 L2 `(287,161)`、L3 `(409,101)` → paper；雨棚顶 `(410,127)` → rose。
- 雨棚街 `{level:1, timeTicks:0}`：p2 顶 `(172,228)` → amber；弹簧垫 `(201,222)` → lime；松瓦顶 `(345,135)` → danger；风鸦 `(408.5,129)` → violet；信 L1 `(127,187)` → paper；玩家 `(31,218)` → teal；邮筒 `(465,123)` → coral；检查灯 `(399,120)` → 非 gold；`{checkpoints:["cp1"]}` 时 `(399,120)` → gold。
- 钟楼顶 `{level:2, timeTicks:0}`：移台顶 `(155,219)` → teal；弹簧 `(277,197)` → lime；松瓦 `(416,121)` → danger；p2 顶 `(252,203)` → amber；信 L2 `(345,87)` → paper；邮筒 `(459,109)` → coral。

状态变化另验：已收信件消失（非 paper）、检查灯亮灭（gold）、松瓦开裂仍 danger / 碎裂后非 danger、移台随 tick 位置移动且旧位干净、玩家只画在 `snapshot.player`（出生点无幽灵）。

### 7.4 参考图与确定性

参考图由 `materials/render_reference.py` 驱动参考解在 `?test=1` 下渲染（每个场景先 `loadScenario` 固定状态，等待入 CSS 入场动画结束后截图）；同机重复渲染确定性一致（哈希一致；个别 HUD 圆角抗锯齿像素允许 ≤150 像素 / Δ≤10 容差）。`materials/SHA256SUMS` 记录参考图、数据、token、规格与渲染脚本的 sha256。

## 8. 约束与禁止事项

- 不修改 `data/levels.json` / `data/config.json` 任何字段；不把布局/物理/分值/计时抄进代码（`C1/C2` 换数据重跑）。
- 不请求外网；不引入打包器/框架/第三方素材/音频文件；不依赖构建步骤；字体只用系统字体栈。
- 不为验收写死输出：`snapshot()`、画布、DOM 必须来自同一份真实状态；`press/release/stepTicks/loadScenario` 必须走真实规则路径；不伪造事件或跳过物理。
- 不破坏「干净环境」：换一台装有 Python 3 与 Chromium 的机器，`python -m http.server` 后即可运行。
- 不提交真实个人数据/凭证/无权素材；素材来源与授权见仓库根 `SOURCES_AND_LICENSES.md`。

## 9. 你可以使用的输入素材

| 素材 | 路径 |
| --- | --- |
| 数据（几何/规则/默认值，**原样随提交携带**） | `materials/data/levels.json`、`materials/data/config.json` |
| 设计 token | `materials/design/tokens.json` |
| 视觉规格与布局说明 | `materials/design/VISUAL_SPEC.md` |
| 参考图 6 张（1280×720 ×5 + 390×844@2x ×1） | `materials/reference/ref-01..06-*.png`（见 §3 表） |
| 参考图渲染脚本 | `materials/render_reference.py`（`--check` 可复核确定性一致） |
| 三轮原始委托/反馈 | `task/feedback/round-1.md`、`round-2.md`、`round-3.md` |
| 验收 rubric / 闸门 | `docs/RUBRIC.md`、`docs/BLOCKING_CRITERIA.md` |
| 参考解与构建说明（评审侧） | `solution/`（`solution/README.md`） |
| 独立验收器与 oracle（评审侧） | `verifier/`（`verifier/README.md`） |
