# EAVES POST 独立验收器（verifier）

> 判分器 + 独立规则账本 + 换数据复跑 + 10 变异体 + 跨浏览器冒烟。**不 import 参考解代码**：通过 headless Chromium 驱动提交根，只走公开的 `window.__EAVES__` 契约、DOM、画布像素与数据文件。

## 用法

```bash
# 在仓库根（deliveries/clawhunt-9836）
python verifier/run_verifier.py --submission solution --out evidence/verifier-reference.json
# 期望：score 100/100 | status: resolved | gate failures: none

# 调试子集（不写完整 verdict）
python verifier/run_verifier.py --submission solution --only B5,B10,E1

# 变异体（10 个，每个只跑期望捕获的检查）
python verifier/mutants/apply_mutants.py --out evidence/mutants.json --txt evidence/mutants.txt

# 跨浏览器冒烟（Chromium 全流程 + Firefox）
python verifier/cross_browser_smoke.py
```

依赖：Python 3.10+、`playwright`（Chromium；跨浏览器另需 Firefox）、`Pillow`。`--submission` 指向提交根（含 `index.html`、`data/levels.json`、`data/config.json`、`design/tokens.json`）。

## 28 项检查（共 100 分，9 条闸门）

| 组 | 检查 | 权重 | 闸门 | 断言要点 |
| --- | --- | --- | --- | --- |
| 启动与契约 | A1 交付与数据原样 | 3 | ✅ | 入口/3 模块/CSS/README；data+tokens 与 `materials/` 语义一致；源码体量 |
| | A2 干净启动/零外网 | 3 | ✅ | 0 pageerror/console.error；请求全同源；无外链；idle READY；`?test=1` 不自动推进 |
| | A3 testid 与可见性 | 3 | | 30 个 testid 唯一；桌面 25 项可见；触屏/toast 初始隐藏 |
| | A4 快照契约 + tokens | 4 | | 30 字段 + player 9 字段；idle 初值；20 个 `--c-*` = tokens；字体生效 |
| 规则与确定性 | B1 移动/跳/可变跳/土狼/缓冲/单向 | 4 | | 132 px/s；满跳 40–42px、点按 10–13px、截断 -105；土狼 6 tick 边界；缓冲 5 tick 边界；单向穿下/落上 |
| | B2 物理不变量（整轮） | 5 | ✅ | 1086 tick 逐 tick：有限数/速度帽/边界/不嵌实体/接地支撑/不掉穿；终态无伤 victory |
| | B3 弹簧 | 3 | | 站立/跑过触发；`vy=-430` 不截断；上升 97.5–101px；单次触发；落 p3 |
| | B4 移台 | 4 | | tick 90/110/180 位置 202/190.444/150；全程 `ground=m1`；tick 50 跳离（tick 51 事件） |
| | B5 松瓦 | 4 | ✅ | 23 tick cracking、24 broken + 事件、203/204 复位 + 事件 + 落 p5；重生复位 |
| | B6 信件/检查点/得分/BEST | 4 | ✅ | 事件字段精确；不重复；数据顺序；检查灯一次；best 单调/保留 |
| | B7 受伤/重生/无敌/结束 | 5 | ✅ | 掉落 27 tick、有/无检查灯重生点、风鸦 tick 1、无敌 10/11 边界、两种 gameover、重开保 best |
| | B8 过关/奖励/连关/胜利 | 5 | ✅ | 500/800 奖励；90 tick 间幕；跳过；victory tick 96/766/3300；整轮 1086 tick/3300/816/事件计数 |
| | B9 暂停/重开/守卫 | 3 | | idle 守卫；暂停冻结；start/jump 恢复；restart 重置保 best |
| | B10 oracle + 确定性 | 5 | ✅ | 10 条场景独立账本 0 差异；双页快照一致；重开重放一致 |
| 数据驱动 | C1 换 config | 4 | | 13 项规则/物理跟随 config_alt |
| | C2 换布局 + tokens | 4 | | 12 个新位置/新色样点命中、旧位干净；alt 收信/落地/过关 |
| 交互与界面 | D1 HUD/遮罩/toast | 3 | | 六态 HUD/遮罩/toast/进度/列表/印章与快照同步 |
| | D2 键盘 | 3 | | Enter/Space/←/A/→/D/P/Esc/R/M |
| | D3 按钮 + 音效 + 触屏 | 3 | | 4 按钮；音效落盘 + aria；移动触屏三键 + idle 开局 |
| | D4 响应式 | 3 | | 1280×720 无溢出/三栏/16:9 ≥600px；390×844 无横向溢出/画布 ≥300/触屏首屏可达 |
| 视觉与合规 | E1 语义配色 | 6 | ✅ | 三站 19 个样点（天空/瓦/信/邮差/邮筒/灯/雨棚/弹簧/松瓦/风鸦/移台） |
| | E2 状态变化 | 3 | | 信消失、灯亮灭、松瓦开裂/碎裂、移台随 tick、玩家位置 |
| | E3 确定性 + 参考图 | 3 | | 双页截图一致（≤150px/Δ≤10）；6 参考图尺寸/哈希 |
| | E4 对比度 + 动效 + ARIA | 2 | | tokens/计算样式对比度；reduced-motion；aria-label/role/focus |
| 持久化与合规 | F1 BEST + 音效持久化 | 3 | | 整轮落盘；刷新恢复；低分不覆盖；重开保留 |
| | F2 来源/授权/指纹/去重 | 3 | | SOURCES/LICENSE/DOCS；无外链/无 Math.random；identify 指纹；同批 0 相同 |
| | F3 四部分 + rubric/闸门 + 数据 | 3 | | 30 testid/30 字段；28 行/权重 100/9 闸门映射；三站数据自洽 |
| | F4 证据包 | 2 | | tests≥60 passed、10/10 变异体、0 重复、Chromium+Firefox、6 截图、≥25 哈希、verifier 100/100 |

> 闸门：A1、A2、B2、B5、B6、B7、B8、B10、E1（共 9 条）。`status`：`resolved`（28/28）/ `gate_failed`（任一闸门失败）/ `partial`（无闸门失败但有一般项失败）/ `subset`（`--only` 调试）。

## 独立 oracle（`oracle.py`）

- 输入：`config` + `levels` 基准、场景初始快照、事件流（从初始快照之后）、终态快照。
- 不跑物理、不读参考代码：按 TASK §5 的规则逐事件重算账本：
  - `letter`：唯一性、数据顺序、`count/total/score/best`、+`letterScore`；
  - `checkpoint`：一次性、顺序、事件里的列表；
  - `hurt` → `respawn`：同 tick、`hearts-1`、重生点 = 最后一个已激活检查灯（否则 `spawn`）、`reason/checkpoint`；
  - `hurt` → `game_over`：同 tick、`hearts==0`、`score/best`、终态相位；
  - `clear`：`allLetters/perfectBonus/bonus/score/best`、`timeTicks` 入账、`lastClear`；
  - `level_start`：索引/关卡 id、信件/检查灯清零、计时重置；
  - `victory`：末站已清、`timeTicks == 各站用时之和`、`score/best`；
  - `pause/resume` 交替；`start/restart` 重置账本；`jump/spring/crumble` 事件 payload 校验；
  - 终态：`phase/score/best/hearts/letters/checkpoints/levelIndex/lastClear/lastEvent/time` 全部对拍。
- 覆盖（`scenarios.py`）：掉落+检查灯、信件、风鸦重生、风鸦末心、部分过关+自动下一站、完美过关+胜利、完美过关+间幕、重开、暂停、整轮 1086 tick。
- 物理层不预测轨迹：由 B2 的不变量（边界/速度/不嵌入/接地支撑/不掉穿）与 B10 的确定性回放覆盖；规则层与物理层在事件处严格对齐。

## 数据驱动复跑（`custom_data/`）

- `config_alt.json`：`startingHearts 2`、`invulnTicks 20`、`letterScore 250`、`clearBonus 700`、`perfectBonus 450`、`intermissionTicks 30`、`toastTicks 40`、`crumble {breakTicks 12, respawnTicks 60}`、`maxRun 150`、`jumpVel 320`、`gravity 800`、`springVel 480`、`coyoteTicks 3`、`jumpBufferTicks 2`。
- `levels_alt.json`：三站平台/单向下移、弹簧/松瓦/风鸦/移台/信件/检查灯/邮筒全部换位（如 p1 顶 226、弹簧 (200,226)、松瓦 (332,140)、风鸦 A=(400,132)、移台 (136,222)+52、钟楼顶 target (450,100)）。
- `tokens_alt.json`：`teal/amber/lime/danger/coral/violet/gold/rose/paper` 等 9 色替换。
- 验收器把提交复制到临时目录分别替换后再跑 C1/C2；参考解仍全过（`evidence/verifier-reference.json` 中 C1/C2 通过）。

## 变异体（`mutants/apply_mutants.py`）

10 个语义变异，逐个注入参考解副本并只跑「期望捕获」的检查：

| ID | 变异 | 期望检查 |
| --- | --- | --- |
| M01 | 收信 +101（多 1 分） | B6 |
| M02 | 按跳不填缓冲（jumpBufferTicks=0） | B1 |
| M03 | 弹簧初速 ×0.85 | B3 |
| M04 | 移台不载人 | B4 |
| M05 | 松瓦晚 1 tick 碎 | B5 |
| M06 | 重生不复位松瓦 | B5 |
| M07 | 无敌帧被忽略（风鸦） | B7 |
| M08 | 完美投递奖励恒 0 | B8 |
| M09 | maxRun 写死 132（不读 config） | C1 |
| M10 | 移台绘制写死基准位置（不随 tick/布局） | C2 |

每条应记录 `captured=true` 与失败详情；若某条未被捕获，脚本 exit 1。

## 结果文件

- `verifier-reference.json`：参考解得分、逐项结果、耗时、分组小计、闸门失败。
- `mutants.json` / `mutants.txt`：10 变异体捕获情况。
- 人读摘要：`evidence/verifier-reference.txt`。

## 已知边界

- 只对 Chromium 做全量验收；跨浏览器冒烟见 `cross_browser_smoke.py`（Chromium 整站 1 + Firefox 同流程 + 移动视口布局）。
- E3 的参考图哈希校验针对包内 `materials/`，不要求候选提交与参考图逐像素一致；候选只被要求「同场景两次截图一致」。
- 验收器默认在 Linux/macOS/Windows 均可运行；本包实测环境见 `evidence/env.txt`。
