# EAVES POST · 视觉规格（VISUAL_SPEC）

> 配套 `materials/design/tokens.json` 与 `materials/reference/ref-01..06-*.png`。参考解实现见 `solution/src/render.js`、`solution/styles.css`。
> 画布逻辑坐标 **480×270**（x 左→右 0..480，y 上→下 0..270）；后备像素 960×540（2x）。页面视口桌面 1280×720、移动 390×844。

## 1. 语义色（tokens.color）

| token | 值 | 用途 |
| --- | --- | --- |
| `ink` | #150F26 | 页面/画布最底色、前景压暗 |
| `night` | #241A3E | 夜空顶部 |
| `panel` | #2A2045 | 面板/卡片/遮罩卡片底 |
| `panelAlt` | #352952 | 瓦体、次级按钮、条目底 |
| `surface` | #403160 | 松瓦体、按下/悬停、次级表面 |
| `line` | #5B4A85 | 面板描边、砖缝、分隔线 |
| `lineBright` | #8A71B8 | 灯柱、吊绳、次级文字、focus 前色 |
| `text` | #FFF3E0 | 主文字/数值 |
| `muted` | #D6C6E6 | 正文说明、标签 |
| `amber` | #FFB454 | 青瓦顶带、灯串、邮差帽、挎包 |
| `amberBright` | #FFDE9E | 瓦面高光、toast 文字、按钮高光 |
| `coral` | #FF7E5F | 邮筒箱体、地平线暖光 |
| `rose` | #FF6E9C | 雨棚顶带、围巾、邮筒顶盖 |
| `teal` | #4FD8CE | 雨衣、移台顶带、弹簧高光 |
| `tealDim` | #2B9A96 | 青色暗部（按钮/装饰） |
| `lime` | #BDF26B | 弹簧垫 |
| `violet` | #C0A6FF | 风鸦身体/头 |
| `paper` | #FFF4DC | 信封、月亮、邮差脸、高光 |
| `danger` | #FF5A6E | 松瓦顶带/裂纹、危险提示 |
| `gold` | #FFCC63 | 火漆、检查灯亮、弹簧圈、投递口、窗灯 |

字体：`font`（系统栈）用于 UI/中文/标题；`fontMono`（等宽系统栈）用于 HUD 数值、kicker、标签。不加载任何网络字体。圆角：`sm 6 / md 10 / lg 16 / pill 999`。

## 2. 画布场景（由后到前）

1. **天空**：垂直渐变 `night` → 暮色紫（约 y 124）→ 暖紫红（y 167）→ 珊瑚（y 192）→ 深紫（y 211）→ `ink`；顶部 26px 轻压暗。
2. **星点**：34 颗固定位置（确定性公式，非随机），`paper` 色、亮度随 `tick` 正弦呼吸（0.22–0.62 alpha）。
3. **月亮**：右上 (414,46) r17 `paper` + `gold` 光晕 + `amber` 环形山。
4. **钟楼**（仅第三站）：x 26..98、y 34..194 的塔身 + 三角屋顶（`coral` 描边）+ `paper` 钟面（r13、`gold` 环、`ink` 指针、`amber` 刻度）。
5. **城镇剪影**：12 栋 `#1D1535` 建筑（顶 150–190、底 270），顶部 `coral` 细边，暖色窗灯（`gold`/`amber`，确定性点亮）。
6. **挂灯串**（仅第二站）：0→480 的悬链线 + 9 盏 `gold`/`rose` 交错的灯（带光晕与轻摆）。
7. **雨丝**（第二、三站）：26 条 2.4×8 的斜线，`muted` 0.2 alpha，位置由 `timeTicks` 平移（确定性）。
8. **实体**（按层）：邮筒 → 检查灯 → 平台 → 单向雨棚 → 移台（含吊绳）→ 松瓦 → 弹簧 → 信件 → 风鸦 → 邮差。
   - 平台：`panelAlt` 圆角体 + 6.5px `amber` 顶带（2px `amberBright` 高光 + 两端 `coral` 端帽）+ `line` 砖缝（横 16px / 竖 12px）+ 底部向 `ink` 渐隐（从 y+8 到 y+h，alpha 0→0.72）+ 底部投影。
   - 单向雨棚：`surface` 体 + 5px `rose` 顶带 + `rose` 斜纹 + 顶部 `paper` 高光 + 两端 `lineBright` 吊绳。
   - 移台：两根 `lineBright` 吊绳（从画布顶到台面）+ `panelAlt` 体 + 4.6px `teal` 顶带 + `gold` 铆钉。
   - 松瓦：`surface` 体 + 5px `danger` 顶带 + 两条折线裂纹（开裂时转 `amberBright` 并随 `timer/breakTicks` 加粗）；碎裂 → 只画 `line` 虚线轮廓 + 0.22 `surface` 底。
   - 弹簧：`lime` 垫（26×5.2）+ `gold` 弹簧折线 + `lime` 光晕呼吸 + 中央 `ink` 小上箭头。
   - 检查灯：`lineBright` 灯柱 + `panelAlt` 底座 + 圆灯（亮：`gold` + 呼吸光晕 + `paper` 高光；灭：`panelAlt` 填 + `lineBright` 描边）。
   - 信件：`paper` 信封 14×10（圆角 1.6）+ `amber` 折线 + `gold` 火漆（r2.3）；上下轻浮 `sin(tick*0.12 + i*1.3)*1.5`，带 `gold` 光晕。
   - 风鸦：`violet` 椭圆身体（6.6×4.3）+ 头（r3.2）+ 扇动翅膀（`paper` 0.5 近翅 + `ink` 0.35 远翅，相位 `tick*0.55`）+ `gold` 喙 + `ink` 眼。
   - 邮差：`teal` 雨衣（12×11.2 圆角）+ `paper` 脸（r4.4）+ `amber` 帽 + `amberBright` 帽檐 + `coral` 帽徽 + `rose` 围巾（随朝向与正弦摆动）+ `amber` 挎包 + `ink` 眼/扣 + 深色腿/靴（跑动 `sin(x*0.42)` 摆腿）；`onGround` 时脚下椭圆影子；`invulnTicks>0` 每 3 tick 闪烁（alpha 0.45）。14×18，脚底 y 与平台顶对齐。
9. **采样锚点**（验收用，详见 TASK §7.3）：天空 (10,8)；p1 顶 (20,223)；信 L1 (138,189)；邮差 (x+7, y+11)；邮筒 (x+11, y+15)；检查灯 (cp.x+7, cp.y+6)；雨棚 (x+w/2, y+3)；弹簧 (x+5, y+3)；松瓦 (x+w/2, y+3)；风鸦 (x+10.5, y+5)；移台 (当前 x+w/2, y+3.2)。

## 3. 页面布局

- **桌面 1280×720**（`--c-panel` 面板、`--c-line` 描边、圆角 14）：
  - `.app` 100vh、最大 1600、内边距 12×18、纵向 10px 间距；`overflow:hidden`（不出现滚动条）。
  - `.hud`：品牌（30px 琥珀渐变信封标 + `EAVES POST` mono 13/700 + 檐上邮差·黄昏投递 9.5）；6 个 stat（SCORE/ROOF/TIME/LETTERS/HEARTS/BEST，label 8px mono，value 14.5px mono，SCORE 为 `amber`，HEARTS 为 `rose`，每项左侧 1px `line` 分隔）；右侧 3 个 32px 图标按钮（暂停/重开/音效；音效按下 `amber`）。
  - `.layout` 网格 `188px / 1fr / 208px`、12px 间距：`.rail`（简报：kicker、标题、导语、三站要点、按键表、规则提示、底部 mono 印章）；`.stage`（`stage-head`：标题 + 168×7 进度条；`.board-wrap` 圆角 16、边框 `line`、16:9 画布、`.scanlines` 扫描线、toast、overlay）；`.sidebar`（三块 panel：三站屋檐、信件追踪、图例 2 列）。
  - `.footer`：左品牌、中「三站屋檐 / 九封急信 / 一只邮筒」、右 `480×270 · 60 Hz · deterministic`（8px mono，`lineBright`）。
- **移动 390×844**：`.rail` 隐藏；`.hud` 换行（品牌 + 图标按钮一行，stats 3 列 ×2 行的小卡）；`.layout` 单列；画布 370×208；触屏区 3 键（◀ ▶ 跳，高 56，跳占 1.5 宽、琥珀渐变）；其下依次三站屋檐、信件追踪、图例；footer 隐藏；`html,body { overflow-x: hidden }`，任何可见元素不得越过 390px。
- **遮罩**：`.overlay` 覆盖画布，深紫半透明 + 径向暖光 + 2px 模糊；`.overlay-card` 居中（最大 78%，深紫渐变、`lineBright` 描边、暖色内描边、圆角 18、`cardIn` 0.2s 入场）；kicker 9px `amber` 字距 .24em；标题 34px mono 800、暖色投影；详情 12.5px `muted`；`btn-start` 胶囊（`amberBright→amber→coral` 渐变 + `ink` 字 + 光晕）。
- **toast**：画布顶 12px 居中胶囊（`panel` 0.95 底、`amber` 边、`amberBright` 11px mono、光晕、`toastIn` 0.18s）；`[hidden]` 时 `display:none`。
- **动效**：仅遮罩入场、toast 入场、进度条宽度过渡；无无限循环动画（保证截图确定性）。`prefers-reduced-motion: reduce` → 全部动画/过渡关闭、`.scanlines` 隐藏、遮罩去模糊；`<html data-motion="reduced">`。
- **对比度**：`text`/`paper` 对 `panel` ≈ 13.8:1；`muted` 9.4:1；`amber` 8.6:1；`teal` 8.7:1；`danger` 5.0:1；`text` 对 `ink` 17:1。

## 4. 参考图场景（`materials/render_reference.py`）

| 文件 | 视口 | 状态（`loadScenario` 参数 → 操作） |
| --- | --- | --- |
| `ref-01-idle.png` | 1280×720 | 默认 idle（READY 遮罩） |
| `ref-02-playing.png` | 1280×720 | `{level:0, score:300, letters:["L1","L2"], checkpoints:["cp1"], timeTicks:118, player:{x:300,y:172}}` |
| `ref-03-spring.png` | 1280×720 | `{level:1, score:100, letters:["L1"], timeTicks:86, player:{x:206,y:176,vx:132,vy:-210}}` |
| `ref-04-levelclear.png` | 1280×720 | `{level:1, score:800, letters:["L1","L2","L3"], checkpoints:["cp1"], timeTicks:252, player:{x:442,y:114}}` → `stepTicks(1)` |
| `ref-05-victory.png` | 1280×720 | `{level:2, score:2500, letters:["L1","L2","L3"], checkpoints:["cp1","cp2"], timeTicks:360, totalTimeTicks:760, player:{x:430,y:100}}` → `press('right')` → `stepTicks(8)` → `press('start')` |
| `ref-06-mobile.png` | 390×844@2x | 同 `ref-03-spring` 场景，移动视口 |

参考图由参考解在 `?test=1` 下渲染（无自动推进、无随机数、无限循环动画不存在）；`render_reference.py --check` 可复跑比对（哈希一致或 ≤150 像素 / Δ≤10 抗锯齿容差）。
