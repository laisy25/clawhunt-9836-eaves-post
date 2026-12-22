# 原始需求 → 参考成品 → 用例 / 验收 追溯表（TRACEABILITY）

> 把 `task/feedback/round-1..3.md` 与 `task/TASK.md` §4（R1–R3）逐条映射到实现文件、参考解用例名与 verifier 检查 id，用于人工复核「验收 2：与原始需求逐条对应」。
> 用例名省略 `tests/` 前缀；verifier 检查 id 见 `docs/RUBRIC.md`。

| 需求 | 实现位置（`solution/`） | 参考解用例（`solution/tests/`） | verifier |
| --- | --- | --- | --- |
| R1-01 480×270 画布 / 960×540 后备 | `index.html`、`src/render.js` | `test_palette_roof1`、`test_desktop_layout` | A4、E1 |
| R1-02 跑动加速/最高速/摩擦/空中控制/边界 | `src/engine.js` `tickOnce` 水平段 + `stepSub` X | `test_run_acceleration_and_max_speed`、`test_friction_stops_player` | B1、B2 |
| R1-03 可变高度跳 / 截断 / 重力 / 最大下落 | `engine.js` `doJump`、竖直段 | `test_full_jump_apex_and_event`、`test_jump_cut_short_hop`、`test_gravity_and_air_velocity` | B1 |
| R1-04 土狼时间 6 tick | `engine.js` 起跳检查 + 计时段 | `test_coyote_time_window` | B1、C1 |
| R1-05 跳跃缓冲 5 tick + 落地当 tick 起跳 | `engine.js` `press('jump')`、落地缓冲跳段 | `test_jump_buffer_window`、`test_no_double_jump_in_air` | B1、C1 |
| R1-06 单向雨棚可下穿上落 | `engine.js` `stepSub` one-way 段 | `test_one_way_pass_through_and_land` | B1、B2 |
| R1-07 三站屋顶/信/灯/邮筒/出生点 | `data/levels.json`、`engine.js` `loadLevel` | `test_letter_collect_score_best_toast`、`test_checkpoint_activation`、`test_clear_bonus_without_all_letters` | B6、B8、F3 |
| R1-08 3 心 / 掉落 / 风鸦 / 重生 / 无敌 / 结束 | `engine.js` `hurt` | `test_fall_respawn_at_checkpoint`、`test_fall_without_checkpoint_respawns_at_spawn`、`test_invulnerability_window`、`test_gameover_on_last_heart_by_fall` | B7、C1 |
| R1-09 过关 +500/+300 与 90 tick 间幕 | `engine.js` `clearLevel`、`advanceLevel` | `test_clear_bonus_without_all_letters`、`test_clear_perfect_bonus_with_all_letters`、`test_intermission_auto_advances_after_90_ticks`、`test_victory_after_final_roof` | B8、C1 |
| R1-10 暂停 / 重开 / 跳间幕 | `engine.js` `setPaused`、`restart`、`press` | `test_pause_freezes_simulation`、`test_pause_guards`、`test_restart_resets_run_but_keeps_best`、`test_intermission_can_be_skipped` | B9 |
| R1-11 60 Hz × 2 子步 / 零随机 / 同输入同结果 | `engine.js` 全文件 | `test_full_run_clears_all_roofs`、`test_render_determinism_two_pages` | B10、B2、E3 |
| R1-12 `?test=1` / 钩子 / 实时循环 | `src/main.js` `stepTicks`、`startLoop`、`window.__EAVES__` | `test_test_mode_manual_stepping`、`test_realtime_mode_advances_without_test_flag`、`test_hooks_version_and_invalid_actions` | A2、A4、B10 |
| R2-01 弹簧雨棚（非碰撞体、-430 不截断、跑过触发） | `engine.js` 弹簧段；`data/config.json` `springVel` | `test_spring_bounce_height`、`test_spring_triggered_by_running_over_pad` | B3、C1 |
| R2-02 吊脚移台三角波 + 携带 + 跳离 | `engine.js` `movingBox`、携带段；`render.js` | `test_moving_platform_carries_standing_player`、`test_jump_off_moving_platform` | B4、C2 |
| R2-03 松瓦 24 开裂 / 180 复位 / 重生复位 | `engine.js` 松瓦段、`hurt` | `test_crumble_breaks_after_break_ticks`、`test_crumble_restores_after_respawn_ticks`、`test_crumble_resets_on_respawn` | B5、C1 |
| R2-04 风鸦往返 / 命中 / 无敌窗口 | `engine.js` `crowBox`、风鸦段、`hurt` | `test_crow_hit_respawns_at_checkpoint`、`test_invulnerability_window`、`test_gameover_on_last_heart_by_crow` | B7、C1 |
| R2-05 计分 / BEST 单调 / 完美奖励 | `engine.js` 信件段、`clearLevel`；`main.js` `persistBest` | `test_letter_collect_score_best_toast`、`test_clear_perfect_bonus_with_all_letters`、`test_best_tracks_score_monotonically` | B6、B8、F1 |
| R2-06 检查灯一次性 + 重生点规则 | `engine.js` 检查灯段、`respawnPoint` | `test_checkpoint_activation`、`test_fall_respawn_at_checkpoint`、`test_crow_hit_respawns_at_checkpoint` | B6、B7 |
| R2-07 数据全外置 | `data/levels.json`、`data/config.json`、`data/design/tokens.json` 读取（`main.js` fetch） | `test_data_files_match_materials`、`test_levels_data_integrity`、`test_config_integrity` | A1、C1、C2、F3 |
| R2-08 三站机关分布 | `data/levels.json`；`render.js` 分支（灯串/雨丝/钟楼） | `test_levels_data_integrity`、`test_palette_roofs_2_and_3` | F3、C2、E1 |
| R3-01 视觉/参考图/tokens 生效 | `src/render.js`、`styles.css`、`main.js` `applyTokens` | `test_tokens_injected_as_css_vars`、`test_palette_roofs_2_and_3`、`test_reference_images_and_hashes` | A4、E1、E3 |
| R3-02 桌面三栏 / 无溢出 / 16:9 | `index.html`、`styles.css` | `test_desktop_layout` | D4 |
| R3-03 移动单列 / 触屏首屏可达 / 无横向溢出 | `styles.css` `@media`、`main.js` `bindHold` | `test_mobile_layout`、`test_mobile_touch_controls` | D4、D3 |
| R3-04 五态遮罩与精确文案 | `main.js` `updateUI`；`index.html` | `test_idle_hud_and_overlay_copy`、`test_pause_overlay_and_button_state`、`test_levelclear_overlay_copy`、`test_gameover_overlay_copy`、`test_victory_overlay_copy` | D1 |
| R3-05 toast 映射与 90 tick 生命周期 | `engine.js`（`toast` 写入）、`main.js` | `test_letter_collect_score_best_toast`、`test_toast_lifecycle_90_ticks` | D1、B6、B7、B8 |
| R3-06 对比度 | `design/tokens.json`、`styles.css` | `test_contrast_tokens_and_computed` | E4 |
| R3-07 减弱动效 / ARIA / 焦点 | `styles.css`、`main.js` `applyMotionPreference` | `test_reduced_motion_aria_and_focus` | E4 |
| R3-08 音效合成 / `M` / 持久化 | `main.js` `sfx`、`toggleSound` | `test_sound_toggle_persists_and_aria` | D2、D3、F1 |
| R3-09 BEST 持久化 / 低分不回退 | `main.js` `persistBest`、`boot` | `test_best_persist_and_low_score_does_not_overwrite` | F1 |
| R3-10 验收钩子 / testid / 手动步进 | `main.js`、`index.html` | `test_required_testids_and_desktop_visibility`、`test_snapshot_contract_and_initial_values`、`test_test_mode_manual_stepping` | A3、A4、B10 |

## 交付级（非 R 编号）附加项

| 项 | 实现 / 文档 | 证据 | verifier |
| --- | --- | --- | --- |
| 四部分同仓 | `task/`、`materials/`、`solution/`、`docs/` + `verifier/` | `test_four_parts_present_in_one_repository` | F3 |
| 28 条 rubric / 9 闸门 / 10 变异体 | `docs/RUBRIC.md`、`docs/BLOCKING_CRITERIA.md`、`verifier/mutants/` | `test_rubric_rows_weights_gates_and_mapping`、`test_blocking_criteria_match_rubric`、`evidence/mutants.json` | F3、F4 |
| 来源与授权 | `SOURCES_AND_LICENSES.md`、`LICENSE`、`LICENSE-DOCS.md` | `test_sources_licenses_and_originality` | F2 |
| 干净环境一键复跑 | `scripts/clean_run.py`、`evidence/run_all.py` | 运行输出 `CLEAN RUN PASS` | F4（证据包）、A2 |
| 同批去重 / 指纹 | `identify.py`、`solution/tests/cross_check.py` | `evidence/cross-check.txt`、`evidence/identify.txt`、`evidence/FINGERPRINT.md` | F2 |
