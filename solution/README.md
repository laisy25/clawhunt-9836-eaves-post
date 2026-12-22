# EAVES POST · 檐上邮差 — 参考成品（可运行代码 + 构建说明）

> 本题 #9836 的**参考解**：480×270 黄昏屋檐平台跳跃，三站屋檐、九封急信、一只邮筒。
> 零构建、零外网、零运行时依赖：`index.html` + 原生 CSS/ES Modules + 两份 JSON 数据 + 一份设计 token。
> 参考解与自测的许可：代码 **MIT**；数据/文档/参考图 **CC BY 4.0 / CC0**（见仓库根 `LICENSE`、`LICENSE-DOCS.md`、`SOURCES_AND_LICENSES.md`）。

## 运行（干净环境）

需要 Python 3（仅用于静态服务与测试）与支持 Canvas/ES Modules 的现代浏览器；**没有 npm install、没有打包步骤、没有外部请求**。

```bash
cd solution
python -m http.server 8000
# 打开 http://127.0.0.1:8000/index.html
#   ?test=1  手动步进模式（不按真实时间推进，验收/测试用）
```

必须经 HTTP 打开（页面会 `fetch('data/levels.json')` 等三份同源 JSON）；直接 `file://` 打开会被浏览器拦截。

## 操作

| 输入 | 动作 |
| --- | --- |
| `←` / `A`、`→` / `D` | 左 / 右移动（跑动加速 900 px/s²，最高 132 px/s，空中控制 600） |
| `Space` / `↑` / `W` | 跳跃（按住到 280 px/s 满跳；提前松开在 -120 处截断，点按约 11px、满跳约 41px） |
| `Enter` | 开始 / 继续 / 跳过过关间幕 / 重开一轮 |
| `P` / `Esc` | 暂停 / 继续 |
| `R` | 从头重开（保留 BEST） |
| `M` | 音效开关（WebAudio 合成，无音频文件；状态写入 `localStorage`） |
| 触屏 | `◀` `▶` 移动、`跳` 跳跃（`pointerdown/up`，`touch-action:none`） |

## 一轮怎么玩

三张一屏屋檐（480×270，无滚动）：

1. **青瓦巷 TILE LANE** — 屋顶跳跃、单向雨棚、检查灯；认识满跳/点按、土狼时间（离台 6 tick 内可跳）与跳跃缓冲（按下后 5 tick 内落地立即起跳）。
2. **雨棚街 AWNING ROW** — 踩绿色弹簧雨棚上高台（+99px）、趁松瓦 24 tick 开裂前跳走、躲开巡逻风鸦；松瓦 180 tick 后复位。
3. **钟楼顶 CLOCK ROOF** — 等吊脚移台靠岸（180 tick 往返 52px）、两段弹簧与两盏检查灯，把信送到钟楼顶的邮筒。

- 每站 3 封信：每封 +100；三封全收过关 +300「完美投递」；基础过关 +500。
- 3 颗心：掉下屋檐或被风鸦撞到 -1 心，回到最近亮起的检查灯；45 tick 无敌帧；心归零 → GAME OVER。检查灯/信件/得分不因重生丢失（松瓦会复位）。
- 每站过关间幕 90 tick（可按 Enter/Space 跳过）；三站全清 → `ALL DELIVERED`；`BEST` 落盘 `localStorage["eavesPost.best"]`，刷新恢复且永不被低分覆盖。

## 规则细节（验收口径）

完整规则见仓库 `task/TASK.md` §5–§7；数据契约：

- `data/config.json`：物理（重力 900、最大下落 520、跑动/空中加速、跳跃 280/截断 120、土狼 6、缓冲 5、玩家 14×18、deathY 300、弹簧 430）、规则（3 心、无敌 45、信 100、过关 500、完美 300、间幕 90、toast 90、松瓦 24/180）与存储键。
- `data/levels.json`：三站屋檐的几何/实体坐标（平台、单向雨棚、移台、弹簧、松瓦、风鸦、信件、检查灯、邮筒、出生点）。
- `design/tokens.json`：20 个语义色 + 字体/圆角；页面启动时注入 `:root` 的 `--c-*`，画布也读同一份 token。

**换数据**：验收会替换 `data/config.json`（物理/规则）、`data/levels.json`（布局）或 `design/tokens.json`（配色）后再跑；代码中没有任何写死的几何/分值/颜色（所有坐标、分值、计时、配色都从三份文件读取）。

## 自动验收钩子

`?test=1` 下页面不按真实时间推进，只由 `stepTicks(n)` 推进；`window.__EAVES_READY__` 在数据加载、钩子挂好、首帧渲染后置 `true`。

```js
window.__EAVES__ = {
  version: "1.0",
  snapshot(),           // 完整状态（30 字段，见 TASK §5.7）
  stepTicks(n),         // 仅 ?test=1：推进最多 n 个 tick，返回实际推进数；paused/idle/gameover/victory 返回 0
  press(action),        // 'left'|'right'|'jump'|'start'|'pause'|'restart'|'sound'
  release(action),      // 松开 left/right/jump
  startGame(),          // 重置整轮并立即 playing（保留 best）
  restart(),            // 同 startGame，事件为 restart
  loadScenario(sc),     // 载入指定状态（见 TASK §5.8）
  setPaused(on),        // 仅 playing <-> paused
};
window.__EAVES_READY__; // true 后调用钩子
```

`snapshot()` 是 HUD、画布与验收的唯一事实源：HUD 文本、遮罩、toast、进度条、level-list、letter-tracker 全部由它派生；`press/release/stepTicks/loadScenario` 走同一套真实规则引擎（`src/engine.js`，纯函数、无 DOM、固定 60 Hz × 2 子步、零随机数）。

## 测试

```bash
cd solution
python -m pip install -r requirements.txt      # pytest / playwright / Pillow
python -m playwright install chromium           # 若尚未安装
python -m pytest -q
```

自测覆盖：契约（12）、规则（36）、界面/键鼠/触屏/持久化（15）、视觉/布局（9）、题目包/证据（8）——共 80 条，全部通过见 `../evidence/tests.txt`。测试通过 `conftest.py` 起同源静态服务 + headless Chromium，不联网。

## 文件

```
solution/
├── index.html            页面骨架（30 个 data-testid；rail / stage / sidebar 三栏）
├── styles.css            token 驱动的响应式样式（1280×720 三栏 / 390×844 单列）
├── src/engine.js         纯规则引擎（状态机、碰撞、跳/弹簧/移台/松瓦/风鸦/计分/关卡流）
├── src/render.js         Canvas 480×270 场景绘制（2x 后备缓冲；纯 snapshot 函数）
├── src/main.js           DOM/输入/存储/音频壳 + `window.__EAVES__` 钩子
├── data/config.json      物理/规则/存储键（唯一事实源）
├── data/levels.json      三站屋檐布局（唯一事实源）
├── design/tokens.json    20 语义色 + 字体/圆角（唯一事实源）
└── tests/                80 条自测 + 去重扫描（cross_check.py）
```

更完整的数据/验收说明见 `../task/TASK.md`、`../docs/RUBRIC.md`、`../verifier/README.md`。
