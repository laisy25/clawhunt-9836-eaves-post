# FINGERPRINT — hand-off manifest (ClawHunt #9836, EAVES POST)

Collection commands (run from the package root; Python 3.10+, stdlib only):

```bash
python identify.py --json            # fingerprint + key_hashes + content_files
python identify.py --compare ../clawhunt-10047   # per-sibling identity diff
python solution/tests/cross_check.py --out /tmp/cross-check.txt
python evidence/make_fingerprint.py  # regenerate this manifest
```

Fingerprint = SHA-256 over `<relative path>:<sha256>\n` for every content file listed below (same rule as `identify.py`; evidence/, reference images under `materials/reference/`, caches and LICENSE* are excluded from the content set; reference images are covered by `materials/SHA256SUMS` and `evidence/sha256sums.txt`).

- package: `clawhunt-9836-eaves-post` (task 9836)
- content files in fingerprint: **55**
- fingerprint: `0e65d0c9a58bb3d9c30b409afdd3903411d1a9c928092076632c22344241907d`

## Key hashes

| path | sha256 |
| --- | --- |
| `task/TASK.md` | `dc65f3bb390df77f28da15c893de12c5e30a6b8b3b3cb2fd7004fd1ac88f61b4` |
| `materials/data/levels.json` | `3b9a8806d4d86449d9cc0e801a14714c4383dd8e840971c2402999c44913f380` |
| `materials/data/config.json` | `326c60781953133a698e2299a4095fa5fd7db4ac514443dc1716dc5931a926fc` |
| `materials/design/tokens.json` | `5e093acde24a95111f935cde7824ab3ce45c145c6c4e12b0084a7a2c7605a4c0` |
| `materials/design/VISUAL_SPEC.md` | `3d2d6c8810f826d37521e26fc754c86ff765cc8b6764a19a40b5cef2e5f09fc2` |
| `materials/reference/ref-01-idle.png` | `a87b3dc7909d283b40a951e633c3b6d82e9c8c452b0ed1ac9da5608526a984ad` |
| `materials/reference/ref-03-spring.png` | `46eb52f21a64228aada9b12d86824a86acfb6c3fedd91939cd1ac469e93e92d1` |
| `docs/RUBRIC.md` | `7a88526e7cbcb9aaccd3d07707939b3d3c172622f47506f7fbffae8c3483bbb6` |
| `docs/BLOCKING_CRITERIA.md` | `01485ba31649d4a26382dfaae7fcd1aa4a2eac6fa2d18f5a4475d4e3d9b67b1e` |
| `SOURCES_AND_LICENSES.md` | `c12ec9bd0a33da6b38bc26d00044d63053a2b96eebb1a435e82e984e17ce8f19` |
| `solution/index.html` | `656ab72ba1bcdaaf64dc51b01972799aae297407add2f6890ae71d120e25bca9` |
| `solution/src/engine.js` | `3cafcf12b2af290224294ec988f788c2912c4f842bf5a70cdc3c66743c0e2b4a` |
| `solution/src/render.js` | `7c865e381dd93e065ddaded46f765d6f28e2ff11faa96a60e6a76b5d9217d44a` |
| `solution/src/main.js` | `8499d8c48ff5d658c4698cf824175de8821e21b058266282f58769fa9b3b0017` |
| `verifier/oracle.py` | `08c4fd1d31a29c6aa5376dc2ad47c7e0793b8d24689693e26e06e57bf89e0f8e` |
| `verifier/run_verifier.py` | `8734f92095a338b992c1b2e4cb7c5e35ae5ea786356c1d7507d28f5a01a363ac` |
| `verifier/scenarios.py` | `3c148d2e3d3e22125d7e74351daa3a6e2087b197048b7c6ea83be25ba9f10b43` |

## Platform-side comparison

- 全量/跨批比对由平台侧执行：对每个 `../clawhunt-*` 交付运行 `python identify.py --compare <dir>`，期望 `identical hashes anywhere: 0`；已有实测结果见 `evidence/cross-check.txt`（`identical content files: 0`）。
- 交付物完整性：`evidence/sha256sums.txt` 逐条校验（`F4` 自动校验 ≥25 条）；素材完整性：`materials/SHA256SUMS`。
- 参考图复现：`python materials/render_reference.py --check`（同机哈希一致或 ≤150 像素/Δ≤10 抗锯齿容差）。

## Content files (path + sha256)

- `DESIGN_NOTES.md` — `d1ad6b182f997173d7a07ff7ee7d22c153b6ad8ef1dab65795cf94575b0e8241`
- `README.md` — `5686696acf3ac3fc7f0367e02c7141a1bf6f7f5a4aef5b2853382e48f22e56a9`
- `SOURCES_AND_LICENSES.md` — `c12ec9bd0a33da6b38bc26d00044d63053a2b96eebb1a435e82e984e17ce8f19`
- `docs/BLOCKING_CRITERIA.md` — `01485ba31649d4a26382dfaae7fcd1aa4a2eac6fa2d18f5a4475d4e3d9b67b1e`
- `docs/RUBRIC.md` — `7a88526e7cbcb9aaccd3d07707939b3d3c172622f47506f7fbffae8c3483bbb6`
- `docs/TRACEABILITY.md` — `26294cc2d5a9c0e293e933cf9dcf40c393d0cb9f3336760c47eead5a445b87de`
- `identify.py` — `ed8cde95958fcf785cebeae018ce1ba57c51aa70041eb54bdd44e38232f874f0`
- `materials/README.md` — `e0a0ce3cf40d774ec375f82d8b2a7b09d98ccf38924d4035af10efc5ee37df3e`
- `materials/data/config.json` — `326c60781953133a698e2299a4095fa5fd7db4ac514443dc1716dc5931a926fc`
- `materials/data/levels.json` — `3b9a8806d4d86449d9cc0e801a14714c4383dd8e840971c2402999c44913f380`
- `materials/design/VISUAL_SPEC.md` — `3d2d6c8810f826d37521e26fc754c86ff765cc8b6764a19a40b5cef2e5f09fc2`
- `materials/design/tokens.json` — `5e093acde24a95111f935cde7824ab3ce45c145c6c4e12b0084a7a2c7605a4c0`
- `materials/reference/ref-01-idle.png` — `a87b3dc7909d283b40a951e633c3b6d82e9c8c452b0ed1ac9da5608526a984ad`
- `materials/reference/ref-02-playing.png` — `25d7a3af385e93ddfe405955413fbdff0eb57b68585a62107803e249d5a68ed2`
- `materials/reference/ref-03-spring.png` — `46eb52f21a64228aada9b12d86824a86acfb6c3fedd91939cd1ac469e93e92d1`
- `materials/reference/ref-04-levelclear.png` — `99adfc93795971fa5dc9965aca1b3180f499f1bf04b0925fd7e3e1994528e63f`
- `materials/reference/ref-05-victory.png` — `047fae787a58ee424339c6d102f727320605f987fdd5d34f36ad7907131db645`
- `materials/reference/ref-06-mobile.png` — `5aa2f49aefb31fe973c84c41714f71834aa5a1ccd685a24e3dbbe81dc06a68b0`
- `materials/render_reference.py` — `4e85038af96a15e954277707173fdaf31d0c8d3d971caa0ee9768b29f20ea677`
- `scripts/clean_run.py` — `49e6744d5a1a341a1d1f64c81b7ed7f456157684a1201dff7ceaa41aa9f4ac29`
- `solution/README.md` — `a1f6de2f26de002dfa5563ff5ae5ca24fd9188e9d0356029a4be79d1be687b9b`
- `solution/data/config.json` — `326c60781953133a698e2299a4095fa5fd7db4ac514443dc1716dc5931a926fc`
- `solution/data/levels.json` — `3b9a8806d4d86449d9cc0e801a14714c4383dd8e840971c2402999c44913f380`
- `solution/design/tokens.json` — `5e093acde24a95111f935cde7824ab3ce45c145c6c4e12b0084a7a2c7605a4c0`
- `solution/index.html` — `656ab72ba1bcdaaf64dc51b01972799aae297407add2f6890ae71d120e25bca9`
- `solution/pytest.ini` — `10c635424627624b7dd84f4a8fab6ab63b4b714a01cb21933c4e0075bd496f47`
- `solution/requirements.txt` — `a9c9a7ac3e0154818aaf000e43b2ccdfb121af2f83cb5f5dd4796895f4b2cf2e`
- `solution/src/engine.js` — `3cafcf12b2af290224294ec988f788c2912c4f842bf5a70cdc3c66743c0e2b4a`
- `solution/src/main.js` — `8499d8c48ff5d658c4698cf824175de8821e21b058266282f58769fa9b3b0017`
- `solution/src/render.js` — `7c865e381dd93e065ddaded46f765d6f28e2ff11faa96a60e6a76b5d9217d44a`
- `solution/styles.css` — `42db291fb8bdae4eed755b491412b540a05ffc951af6d9021f4ae5ae3eec2939`
- `solution/tests/conftest.py` — `ba401c4a61f92e5c601909a06c85cda35666ad1a1163e071e6711eb3422497ca`
- `solution/tests/cross_check.py` — `7fb25c3a7df533347a3451dd2f42316425363458138a261085919a6da172e5b1`
- `solution/tests/eaves_helpers.py` — `9b222c28f0fdc4f9af935f84b9986a857de346b14912a187341135e9a0c213b7`
- `solution/tests/test_contract.py` — `d18759ea3ec2de681dca94975f30d04dc84e563006d4b18fddc3817f30e12da9`
- `solution/tests/test_package.py` — `bcf982729f3575ddd62ad83e19d917f2636795323aa1f29fc698926d7c6f8131`
- `solution/tests/test_rules.py` — `16799176d63f7af2e2e6855d1efe080904ed5fa56e4f54bd7d2525ec2934ca82`
- `solution/tests/test_ui.py` — `feae6e10db8e52dad08c035ee40f65c6270906ff0684850527015146f7ef7062`
- `solution/tests/test_visual.py` — `25b2823e39e212ca9d1316d335091329d44abe7530ce45cd7d1f95a5bdb80efa`
- `task/TASK.md` — `dc65f3bb390df77f28da15c893de12c5e30a6b8b3b3cb2fd7004fd1ac88f61b4`
- `task/feedback/round-1.md` — `f8221c719c73e52ca7d1b9e27e2da9e16f384f412d06f5bde5962cdae2e3fb3e`
- `task/feedback/round-2.md` — `8f1d71ffd79a0ac87baed2aaa97dac1b72e26d5e42f916c95f6fa5792ad47b29`
- `task/feedback/round-3.md` — `88bae08102cf8a89d70502cbf24ec0181404ff654c14bee9143fee574403b0f8`
- `verifier/README.md` — `1b219945614b71de1ad146b2499506da44f53a17e956a00b06b2684510ef5e9b`
- `verifier/cross_browser_smoke.py` — `ad23a80956a356d0ebc4aa9247f93ef51326b3154d4cc5f645d6dc504fd27f99`
- `verifier/custom_data/config_alt.json` — `25bc21438a906ca3fc50f2303947d0d5e9d27359a4c1c038ee5cf18cebeeb1f0`
- `verifier/custom_data/levels_alt.json` — `44ec94b068eb714d48b30883d132b81ca512a1d058545764e4dbe4ab51c1aeab`
- `verifier/custom_data/tokens_alt.json` — `72888dbb0a1d6eb991a3d7facd114a7e3018b73cea3727d0d192eb75608bea85`
- `verifier/data/config.json` — `326c60781953133a698e2299a4095fa5fd7db4ac514443dc1716dc5931a926fc`
- `verifier/data/levels.json` — `3b9a8806d4d86449d9cc0e801a14714c4383dd8e840971c2402999c44913f380`
- `verifier/data/tokens.json` — `5e093acde24a95111f935cde7824ab3ce45c145c6c4e12b0084a7a2c7605a4c0`
- `verifier/mutants/apply_mutants.py` — `3622714e6737c9d70de7d2a37917da3260a3a4a2d5c09d8eca97fa5f8648b686`
- `verifier/oracle.py` — `08c4fd1d31a29c6aa5376dc2ad47c7e0793b8d24689693e26e06e57bf89e0f8e`
- `verifier/run_verifier.py` — `8734f92095a338b992c1b2e4cb7c5e35ae5ea786356c1d7507d28f5a01a363ac`
- `verifier/scenarios.py` — `3c148d2e3d3e22125d7e74351daa3a6e2087b197048b7c6ea83be25ba9f10b43`
