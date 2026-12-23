# EAVES POST · 檐上邮差 — 验收 rubric（28 条是/否判据）

> 适用对象：按 `task/TASK.md` 交付的「平台跳跃 · Visual Coding 网页游戏 · 中等」参考成品（提交根）。
> 判分器：`verifier/run_verifier.py`（28 项加权，共 100 分）。**每条都是二值判断**：满足「是」得全部分值，否则 0 分，不给部分分。
> 闸门（`docs/BLOCKING_CRITERIA.md`）任意一条为「否」→ `status=gate_failed`，即使部分分较高也不予验收；无闸门失败但有一般项为「否」→ `status=partial`；28 条全「是」→ `status=resolved`（100/100）。

## 权重分布

> 条数：视觉 5 条 / 功能 14 条 / 定量 4 条 / 合规 5 条（共 28 条）；权重：视觉 17 / 功能 53 / 定量 16 / 合规 14（共 100 分）。「权重」列不是条数。

| 维度 | 条目 | 权重 | 说明 |
| --- | --- | --- | --- |
| 视觉 | D4、E1–E4 | 17 | 画布语义配色、状态变化、渲染确定性、对比度、动效/ARIA、响应式 |
| 功能 | A3、A4、B1–B9、D1–D3 | 53 | 契约、跑跳/土狼/缓冲、碰撞、弹簧、移台、松瓦、信件/检查点、受伤/无敌/结束、过关/连关/胜利、暂停/重开、HUD/遮罩/toast、键鼠触屏 |
| 定量 | B10、C1、C2、F1 | 16 | 独立 oracle 账本、确定性、换数据、BEST 持久化 |
| 合规 | A1、A2、F2–F4 | 14 | 交付/数据原样、干净启动、来源授权与去重、四部分+rubric、证据包 |

## 判据表（28 条）

| ID | 维度 | 权重 | 闸门 | 达标条件（是/否二值） | 自动检查 | 反例 |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | 合规 | 3 | ✅ | 是：提交根含 `index.html`、`styles.css`、`src/engine.js`、`src/render.js`、`src/main.js`、`README.md`（固定文件与字节门槛见 TASK §2），且 `data/levels.json`、`data/config.json`、`design/tokens.json` 与 `materials/` 语义完全一致、源码体量达交付水准；否：任一缺失或被改动 | `A1`：逐文件存在性 + JSON 与基准逐字段比对 + 源码体量门槛 | 删掉 tokens.json、改掉起点坐标或分值、交空壳文件 |
| A2 | 合规 | 3 | ✅ | 是：`?test=1` 启动后无 pageerror/console.error、无任何外部请求、无外链、idle 态 `overlay-title=READY` 且 280ms 后 tick 仍为 0；否：任一报错、外链或自动推进 | `A2`：监听 console/pageerror/request，检查 idle 快照与 `?test=1` 静默 | 引 CDN 字体、启动即 playing、test 模式也自动跑 |
| A3 | 功能 | 3 | — | 是：TASK §6.1 的 30 个 `data-testid` 全部存在且唯一；桌面 idle 下 25 个指定元素可见，`touch-*` 与 `toast` 隐藏；否：缺 id、重复或可见性错误 | `A3`：批量查询 testid + 可见性矩阵 | 漏 `hud-hearts`；桌面露出触屏按钮 |
| A4 | 功能 | 4 | — | 是：`snapshot()` 含 TASK §5.7 全部 30 字段且 idle 初值正确（phase/tick/score/best/hearts/level/goal/progress/player/events…）；20 个 `--c-*` 等于 tokens，`--font-ui` 生效；否：缺字段、初值错或 token 未注入 | `A4`：字段集合/初值核对 + `getComputedStyle` 读变量 | 少 `soundOn`；`--c-teal` 写死；idle player 不在出生点 |
| B1 | 功能 | 4 | — | 是：9 tick 到 132 px/s、松开 8 tick 停稳；满跳上升 40–42px 并落回 p1、点按 10–13px、松手当 tick 先截到 -120，随后叠加重力得到 -105；空中二段跳无效；离台后第 6 tick 仍可土狼跳、第 7 tick 不可；落地前 5 tick 内按跳在落地 tick 起跳、6 tick 前按过期；单向雨棚可从下穿上并落在顶面 y=106；否：任一不符 | `B1`：跑停/满跳/点按/二段跳/土狼/缓冲/单向七组场景 | 跳跃高度写死、松手不截断、土狼永不失效、单向棚挡头 |
| B2 | 功能 | 5 | ✅ | 是：整轮 1086 tick 逐 tick 不变量全过——有限数、`abs(vx)≤maxRun`、`abs(vy)≤maxFall`、x∈[0,466]、不嵌入平台/移台/松瓦、`onGround` 必有支撑且 `vy=0`、不掉穿 y>270，最终无伤 victory；否：任一 tick 违规 | `B2`：`INVARIANT_RUN_JS` 在真实整轮输入上逐 tick 采样几何/速度/接地 | 高速穿墙、站边缘悬空、掉穿地面、卡在移台里 |
| B3 | 功能 | 3 | — | 是：站在弹簧垫上 1 tick 内 `spring` 事件、`vy=-430`、下一 tick `-415`（不被截断）、最高上升 97.5–101px、每次落地只弹一次；从 x=160 跑过垫子第 14 tick 弹起、第 50 tick 落在 p3（y=114）；否：任一不符 | `B3`：定点弹起 + 跑过触发两组 | 弹簧被松手截断、弹两次、跑过不触发 |
| B4 | 功能 | 4 | — | 是：站在 m1 上 tick 90 时 x≈202、tick 110 时 x≈190.444、tick 180 回到 x≈150 且全程 `ground=m1`；tick 50 起跳在 tick 51 产生 `jump` 事件并离台、起跳后 y<198、vy=-265；否：任一不符 | `B4`：三角波三时点 + 跳离 | 移台不载人、位置公式错、载人时把玩家卡死 |
| B5 | 功能 | 4 | ✅ | 是：站上 c1 第 23 tick `cracking/timer=23` 未碎；第 24 tick `broken/respawnTimer=180` + `crumble` 事件 + 失去支撑；第 203 tick 仍 broken、第 204 tick `intact` + `crumble_restore` 且玩家落 p5（y=222）；带 cp1 时走出 p5 掉落 → `hurt`+`respawn` 到 (392,114) 且松瓦复位；否：任一不符 | `B5`：开裂/复位/重生复位三组 | 2 tick 就碎、永远不复位、重生后仍碎、下坠摔死 |
| B6 | 功能 | 4 | ✅ | 是：L1 → `letter` 事件 `{id:'L1',count:1,total:3,score:100,best:100}`、toast `LETTER 1/3`、HUD `000100`/`1/3`；L2 不重复计分且仍按数据顺序；L3 计数 3；cp1 一次性点亮、toast `CHECKPOINT SET`、盒外不触发；`loadScenario(score:500)` 抬 best、低分不回退、收信后 best=score、重开保留 best；否：任一不符 | `B6`：三封信 + 检查灯 + best 单调四组 | 重复收信、初始信件未按数据排序、检查灯反复触发、best 被清 |
| B7 | 功能 | 5 | ✅ | 是：掉落第 27 tick `hurt(fall,hearts=2)`+`respawn`（无灯→(24,202)，有 cp1→(288,172)）、`invulnTicks=45`；风鸦第 1 tick 先点亮 cp1 再 `hurt(crow)`+`respawn` 到 (392,114)、风鸦 A 点 x≈398.633；`invulnTicks=10` 时前 10 tick 无伤、第 11 tick 受伤且 invuln 重置 45；末心风鸦/掉落 → `game_over`（reason、score、best 正确）、toast 清空、tick 冻结、`press('left')=false`、`press('jump')` 重开且保留 best；否：任一不符 | `B7`：掉落/风鸦/无敌窗口/两种 gameover 六组 | 掉落后不扣心、无敌帧不生效、best 不写、gameover 仍能移动 |
| B8 | 功能 | 5 | ✅ | 是：部分过关 `+500`（score 600、toast `ROOF CLEARED`、`phaseTimer=90`、progress 100）；第 90 tick 自动进下一站（timeTicks 0、total 累加、`level_start` tick 91、站 2 出生点 (24,207)）；完美过关 `+800`（score 1100、toast `PERFECT DELIVERY`）；`start`/`jump` 可跳过间幕且不耗 tick、不产生 jump；钟楼顶过关后第 90 tick → `victory`（event tick 96、score 3300、timeTicks 766、toast 清空、progress 100、stepTicks=0、start 开新轮保留 best）；整轮 1086 tick：score 3300 / total 816 / 3 心 / 9 信 / clear 231·210·375 / 事件计数 letter 9、checkpoint 4、spring 2、jump 10、clear 3、level_start 2、victory 1、hurt 0；否：任一不符 | `B8`：部分过关/自动间幕/完美/跳过/胜利/整轮六组 | 间幕不走、完美奖励错、胜利后还能 tick、整轮少一封信 |
| B9 | 功能 | 3 | — | 是：idle 下 left/right/pause/未知动作/setPaused 全拒绝；暂停冻结 tick/time/玩家/输入，`stepTicks=0`，暂停中按右无效、重复暂停无效；`start`/`jump` 可恢复（jump 不产生跳）；`pause`/`resume` 事件 tick=10 且 `from/phase` 正确；`restart` 重置 tick/time/level/score/letters/checkpoints/toast/lastClear、保留 best、玩家回 (24,202)、事件仅 `restart`；否：任一不符 | `B9`：守卫/暂停/恢复/重开四组 | 暂停还能走、未暂停返回 true、重开清 best |
| B10 | 定量 | 5 | ✅ | 是：10 条 oracle 场景（掉落+检查灯、信件、风鸦重生、风鸦末心、部分过关+自动下一站、完美过关+胜利、完美过关+间幕、重开、暂停、整轮）事件流与终态经独立账本重算 0 差异；两新页面同输入快照完全一致；重开后重放同一计划（除首事件 start/restart 外）快照全等；否：任一差异 | `B10`：`oracle.py` 账本 + 双页快照 + 重放 | 事件字段与快照不一致、清靶/过关/奖励账不平、同输入两次结果不同 |
| C1 | 定量 | 4 | — | 是：换 `config_alt`（心 2/跑速 150/跳速 320·重力 800/弹簧 480/信件 250/过关 700/完美 450/间幕 30/toast 40/松瓦 12·60/无敌 20/土狼 3/缓冲 2）后：HUD 心 `♥♥`、12 tick 到 150、跳上升 ≥55、信 +250、过关 +700、完美 +1150、奖励说明文案变为 +250/+450、间幕 30、弹簧 -480 且上升 ≥125、松瓦 12 碎/72 复位、无敌 20（第 21 tick 受伤）、toast 40、土狼 3（第 3 tick 后失效）、缓冲 2（提前 2 tick 生效/3 tick 过期）；否：任一硬编码 | `C1`：临时副本替换 `data/config.json` 后逐项验证 | 分值写死 100、窗口写死 90、重力写死 900 |
| C2 | 定量 | 4 | — | 是：换 `levels_alt` + `tokens_alt` 后 12 个新坐标样点（p1 顶、L1、玩家、邮筒、弹簧、松瓦、风鸦、m1@0、m1@90、L2、邮筒 3…）按新位置/新色渲染，旧位置干净；`--c-teal/amber/lime/danger/coral/violet/gold/rose/paper` 等于 alt；新布局下 L1 可收、p3 y=140 可站、新邮筒可过关；否：位置或配色写死 | `C2`：临时副本替换 `data/levels.json` + `design/tokens.json` 后采样与玩法验证 | 弹簧/松瓦/风鸦坐标写死、颜色不读 tokens、换布局后旧坐标仍触发 |
| D1 | 功能 | 3 | — | 是：idle/playing/paused/levelclear/gameover/victory 六态的 HUD 文本、`progress-meter data-value`、遮罩标题/kicker/detail、`btn-start`/`btn-pause` 文本与 aria、toast 文本/显隐、`level-list` 状态、`letter-tracker` 计数/印章全部与快照同步；否：任一不同步 | `D1`：六态逐一比对 DOM 与快照 | HUD 分数滞后、toast 永不消失、GAME OVER 明细错 |
| D2 | 功能 | 3 | — | 是：`Enter` 开始、`ArrowRight`/`D`/`ArrowLeft`/`A` 按住与松开、`Space` 跳并在 keyup 释放、`P`/`Escape` 暂停与恢复（Enter 恢复）、`R` 重开、`M` 切音效；否：任一键失效或状态不对 | `D2`：真实 keyboard 事件序列 | 方向键翻页、P 不能暂停、松开键仍按住 |
| D3 | 功能 | 3 | — | 是：`btn-start`/`btn-pause`/`btn-restart`/`btn-sound` 均生效，音效写 `localStorage["eavesPost.sound"]` 并同步 `aria-pressed`；鼠标点击 HUD 按钮后焦点释放，`Space` 仍触发跳跃；390×844 下 `touch-jump` 可从 idle 开局、`touch-left`/`touch-right` 按住/松开、`touch-jump` 在 playing 起跳并松开；否：任一不符 | `D3`：桌面点击 + 移动端 pointer 事件 | 按钮无响应、音效不持久化、触屏按钮按了没反应、HUD 按钮常驻焦点导致 Space 不跳跃 |
| D4 | 视觉 | 3 | — | 是：1280×720 无横/纵溢出，rail 左、board 中、sidebar 右，HUD/标题在画布上方、画布 16:9 且宽 ≥600px、完整在视口；390×844 无横向溢出、画布宽 ≥300、16:9、触屏区在画布下方且底 ≤844、sidebar/legend 在下方、无元素越过 390px；否：任一违约 | `D4`：两视口几何测量 + 溢出扫描 | 桌面滚动条、移动端横向滚动、触屏键被挤出首屏 |
| E1 | 视觉 | 6 | ✅ | 是：按 §7.3 采样——天空 dark；p1 顶 amber；信 paper；邮差 teal；邮筒 coral；未亮灯非 gold、点亮 gold；雨棚 rose；弹簧 lime；松瓦 danger；风鸦 violet；移台 teal；三站全部样点命中；否：任一色类不符 | `E1`：`getImageData` 按 480×270 逻辑坐标取 19 个样点分类 | 邮筒画成绿色、风鸦用暗色、移台画成平台色、未亮灯也发光 |
| E2 | 视觉 | 3 | — | 是：已收信消失（3 处非 paper）；灯亮灭切换；松瓦开裂仍 danger、碎裂后非 danger；m1 在 tick 90 移到新位且旧位干净；玩家只画在快照位置、出生点无幽灵；否：任一不符 | `E2`：状态切换前后同点采样对比 | 信收了还画、松瓦碎了仍显示、玩家残影 |
| E3 | 视觉 | 3 | — | 是：同一场景（雨棚街弹起中）在两张新页面截图一致（哈希一致或 ≤150 像素/Δ≤10）；6 张参考图存在、尺寸正确（1280×720 ×5、780×1688 ×1）且与 `materials/SHA256SUMS` 一致；否：截图漂移或参考资产缺失/哈希不符 | `E3`：双页截图比对 + 参考图哈希/尺寸校验 | 随机粒子/随机雨导致截图漂移、参考图无哈希 |
| E4 | 视觉 | 2 | — | 是：tokens 的 12 个关键色对 panel ≥4.5:1、text 对 ink ≥7:1、muted 对 ink ≥4.5:1；计算样式 `body`/`hud-score`/`overlay-detail` 达标；`prefers-reduced-motion` 下 `data-motion=reduced`、`.scanlines` 隐藏、遮罩动画关闭，恢复后 `full`；按钮/画布/进度/触屏带 aria-label、进度带 `role=meter`、按钮可聚焦且 Enter/Space 均可触发；否：任一不符 | `E4`：WCAG 相对亮度 + 计算样式 + emulate_media + 焦点/ARIA | 灰字对比度 3:1、忽略减弱动效、按钮无 aria-label |
| F1 | 定量 | 3 | — | 是：关音效并通关后 `localStorage["eavesPost.best"]="3300"`、sound `"0"`；刷新后 `best=3300`、`hud-best=003300`、`soundOn=false`、`aria-pressed=false`；低分过关（500）不改 best；`start` 跳关与 `restart` 后 best 仍 3300；否：任一不符 | `F1`：整轮 → 刷新 → 低分结局 → 重开四步 | best 只在内存、刷新归零、低分覆盖最高分 |
| F2 | 合规 | 3 | — | 是：`SOURCES_AND_LICENSES.md` 覆盖训练/评测/改写、MIT + CC BY 4.0 + 原创/零第三方；`LICENSE`（MIT）、`LICENSE-DOCS.md`（CC BY 4.0）在位；源码无外链、无 `Math.random`；`identify.py --json` 给出 64 位指纹；与同批交付 0 个相同内容哈希；否：任一不符 | `F2`：文档关键词 + 源码扫描 + 指纹 + 同批内容哈希交集 | 引用外部字体、照抄同批代码/文档、缺授权说明 |
| F3 | 合规 | 3 | — | 是：四部分（TASK+三轮反馈 / materials / solution / RUBRIC+verifier）同仓齐全；TASK 记录 30 个 testid 与 30 个快照字段；rubric 28 行、权重和 100、每行「是：…；否：…」并引用自身检查 id、分组权重 17/53/16/14、闸门集 = {A1,A2,B2,B5,B6,B7,B8,B10,E1}；`BLOCKING_CRITERIA.md` 9 个标题一致；三站数据自洽（3 信/站、出生点与检查灯落在平台、弹簧贴在平台顶、风鸦/移台/单向棚分布、跳跃与弹簧高度可达）；否：任一不符 | `F3`：解析文档 + 数据完整性断言 | rubric 缺「否」条件、权重和 99、闸门与 rubric 不对应、弹簧不贴平台 |
| F4 | 合规 | 2 | — | 是：`evidence/` 含 tests.txt（≥60 passed、无 failed）、verifier-reference.json（100/100 resolved）、mutants.json（10/10 捕获，id M01–M10）、cross-check.txt（0 相同）、cross-browser.txt（Chromium+Firefox PASS）、env.txt、identify.txt、sha256sums.txt（≥25 条全部校验通过）、INDEX.md、≥6 张截图副本；否：任一缺失或不符 | `F4`：证据文件 + 哈希逐条校验 | 没跑变异体、tests.txt 过期、截图缺失 |

## 参考解实测

- `python -m pytest -q`（`solution/`）：全绿（见 `evidence/tests.txt`）。
- `python verifier/run_verifier.py --submission solution --out evidence/verifier-reference.json`：**100/100，`status=resolved`**，无闸门失败。
- 变异体：`verifier/mutants/apply_mutants.py` 逐条注入缺陷（10 个），每条均被指定检查判「否」（`evidence/mutants.json`）。
- 换数据：C1/C2 在临时副本上替换 `config` / `layout` / `tokens` 后运行，参考解仍全过。
- 跨浏览器：Chromium 全量 + Firefox 冒烟通过（`evidence/cross-browser.txt`）。

## 使用说明

1. 判分只看 verifier 的 28 条结果；人工只复核「反例」列与视觉观感，不改二值口径。
2. 闸门（✅ 列）任一为否 → 直接 `gate_failed`，不再累计「部分分」作为可交付依据。
3. 视觉观感以 `materials/reference/` 6 张参考图为锚；E1/E2 只判语义配色与状态渲染，不要求逐像素复刻。
