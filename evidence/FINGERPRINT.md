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
- content files in fingerprint: **56**
- fingerprint: `e18c80e879b3154b69c978f8a226343df81c41b25e1e690bb25b5c1c722e2901`

## Key hashes

| path | sha256 |
| --- | --- |
| `task/TASK.md` | `199b037448e65cefa549e6e38d1e8b7ceca03cbaff96d10515113a05ae411e7e` |
| `materials/data/levels.json` | `3b9a8806d4d86449d9cc0e801a14714c4383dd8e840971c2402999c44913f380` |
| `materials/data/config.json` | `326c60781953133a698e2299a4095fa5fd7db4ac514443dc1716dc5931a926fc` |
| `materials/design/tokens.json` | `5e093acde24a95111f935cde7824ab3ce45c145c6c4e12b0084a7a2c7605a4c0` |
| `materials/design/VISUAL_SPEC.md` | `3d2d6c8810f826d37521e26fc754c86ff765cc8b6764a19a40b5cef2e5f09fc2` |
| `materials/reference/ref-01-idle.png` | `a87b3dc7909d283b40a951e633c3b6d82e9c8c452b0ed1ac9da5608526a984ad` |
| `materials/reference/ref-03-spring.png` | `46eb52f21a64228aada9b12d86824a86acfb6c3fedd91939cd1ac469e93e92d1` |
| `docs/RUBRIC.md` | `91c765a382dff6cb53eba0de2d7ddce3ea82a3d04e0a9be76832270697730870` |
| `docs/BLOCKING_CRITERIA.md` | `01485ba31649d4a26382dfaae7fcd1aa4a2eac6fa2d18f5a4475d4e3d9b67b1e` |
| `SOURCES_AND_LICENSES.md` | `c12ec9bd0a33da6b38bc26d00044d63053a2b96eebb1a435e82e984e17ce8f19` |
| `solution/index.html` | `656ab72ba1bcdaaf64dc51b01972799aae297407add2f6890ae71d120e25bca9` |
| `solution/src/engine.js` | `3cafcf12b2af290224294ec988f788c2912c4f842bf5a70cdc3c66743c0e2b4a` |
| `solution/src/render.js` | `7c865e381dd93e065ddaded46f765d6f28e2ff11faa96a60e6a76b5d9217d44a` |
| `solution/src/main.js` | `6120a447efaf423c2297f2fb50e9498244e2db8a5e8f333cdff9cbfda2d336b5` |
| `verifier/oracle.py` | `08c4fd1d31a29c6aa5376dc2ad47c7e0793b8d24689693e26e06e57bf89e0f8e` |
| `verifier/run_verifier.py` | `4cad223fc24336df7d9a6a369f873908789f831d8e8cc275d64f85f7f52ce510` |
| `verifier/scenarios.py` | `3c148d2e3d3e22125d7e74351daa3a6e2087b197048b7c6ea83be25ba9f10b43` |

## Platform-side comparison

- 全量/跨批比对由平台侧执行：对每个 `../clawhunt-*` 交付运行 `python identify.py --compare <dir>`，期望 `identical hashes anywhere: 0`；已有实测结果见 `evidence/cross-check.txt`（`identical content files: 0`）。
- 交付物完整性：`evidence/sha256sums.txt` 逐条校验（`F4` 自动校验 ≥25 条）；素材完整性：`materials/SHA256SUMS`。
- 参考图复现：`python materials/render_reference.py --check`（同机哈希一致或 ≤150 像素/Δ≤10 抗锯齿容差）。

## Content files (path + sha256)

- `.github/workflows/verify.yml` — `04df3b4f1f3a0242adaa7d09244e63490fee85405a7d87743cb2f0a497d78589`
- `DESIGN_NOTES.md` — `d1ad6b182f997173d7a07ff7ee7d22c153b6ad8ef1dab65795cf94575b0e8241`
- `README.md` — `4c6892e1072c360f08c136123bcec19b181f600339e234161e16cd31fc832133`
- `SOURCES_AND_LICENSES.md` — `c12ec9bd0a33da6b38bc26d00044d63053a2b96eebb1a435e82e984e17ce8f19`
- `docs/BLOCKING_CRITERIA.md` — `01485ba31649d4a26382dfaae7fcd1aa4a2eac6fa2d18f5a4475d4e3d9b67b1e`
- `docs/RUBRIC.md` — `91c765a382dff6cb53eba0de2d7ddce3ea82a3d04e0a9be76832270697730870`
- `docs/TRACEABILITY.md` — `26294cc2d5a9c0e293e933cf9dcf40c393d0cb9f3336760c47eead5a445b87de`
- `identify.py` — `ed8cde95958fcf785cebeae018ce1ba57c51aa70041eb54bdd44e38232f874f0`
- `materials/README.md` — `d87bc4132acce5f9022144ea244fef37d49bf6b63c30e0c5ed913ca293865009`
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
- `solution/src/main.js` — `6120a447efaf423c2297f2fb50e9498244e2db8a5e8f333cdff9cbfda2d336b5`
- `solution/src/render.js` — `7c865e381dd93e065ddaded46f765d6f28e2ff11faa96a60e6a76b5d9217d44a`
- `solution/styles.css` — `42db291fb8bdae4eed755b491412b540a05ffc951af6d9021f4ae5ae3eec2939`
- `solution/tests/conftest.py` — `ba401c4a61f92e5c601909a06c85cda35666ad1a1163e071e6711eb3422497ca`
- `solution/tests/cross_check.py` — `7fb25c3a7df533347a3451dd2f42316425363458138a261085919a6da172e5b1`
- `solution/tests/eaves_helpers.py` — `9b222c28f0fdc4f9af935f84b9986a857de346b14912a187341135e9a0c213b7`
- `solution/tests/test_contract.py` — `d18759ea3ec2de681dca94975f30d04dc84e563006d4b18fddc3817f30e12da9`
- `solution/tests/test_package.py` — `a98e3380dcfef8402f46f764b67a037a66642dd001d1c9ec87b901c7a820797b`
- `solution/tests/test_rules.py` — `16799176d63f7af2e2e6855d1efe080904ed5fa56e4f54bd7d2525ec2934ca82`
- `solution/tests/test_ui.py` — `e9822a2d7e2d252de3bf0275b213a2e99c406e80376ef01f48ff8b43a7e58dec`
- `solution/tests/test_visual.py` — `496a87af222253a3df92a87e35e397cf9afc263294e32949a1579f459800868e`
- `task/TASK.md` — `199b037448e65cefa549e6e38d1e8b7ceca03cbaff96d10515113a05ae411e7e`
- `task/feedback/round-1.md` — `f8221c719c73e52ca7d1b9e27e2da9e16f384f412d06f5bde5962cdae2e3fb3e`
- `task/feedback/round-2.md` — `8f1d71ffd79a0ac87baed2aaa97dac1b72e26d5e42f916c95f6fa5792ad47b29`
- `task/feedback/round-3.md` — `a370bc07cfb910400a05ba4d19b2399aa24d7cb37e763f06246336afedae010b`
- `verifier/README.md` — `1b219945614b71de1ad146b2499506da44f53a17e956a00b06b2684510ef5e9b`
- `verifier/cross_browser_smoke.py` — `ad23a80956a356d0ebc4aa9247f93ef51326b3154d4cc5f645d6dc504fd27f99`
- `verifier/custom_data/config_alt.json` — `25bc21438a906ca3fc50f2303947d0d5e9d27359a4c1c038ee5cf18cebeeb1f0`
- `verifier/custom_data/levels_alt.json` — `44ec94b068eb714d48b30883d132b81ca512a1d058545764e4dbe4ab51c1aeab`
- `verifier/custom_data/tokens_alt.json` — `72888dbb0a1d6eb991a3d7facd114a7e3018b73cea3727d0d192eb75608bea85`
- `verifier/data/config.json` — `326c60781953133a698e2299a4095fa5fd7db4ac514443dc1716dc5931a926fc`
- `verifier/data/levels.json` — `3b9a8806d4d86449d9cc0e801a14714c4383dd8e840971c2402999c44913f380`
- `verifier/data/tokens.json` — `5e093acde24a95111f935cde7824ab3ce45c145c6c4e12b0084a7a2c7605a4c0`
- `verifier/mutants/apply_mutants.py` — `ab1c71285f45801d6dad01aabef6a9455b3c6000ca1262823194daff2a096d80`
- `verifier/oracle.py` — `08c4fd1d31a29c6aa5376dc2ad47c7e0793b8d24689693e26e06e57bf89e0f8e`
- `verifier/run_verifier.py` — `4cad223fc24336df7d9a6a369f873908789f831d8e8cc275d64f85f7f52ce510`
- `verifier/scenarios.py` — `3c148d2e3d3e22125d7e74351daa3a6e2087b197048b7c6ea83be25ba9f10b43`
