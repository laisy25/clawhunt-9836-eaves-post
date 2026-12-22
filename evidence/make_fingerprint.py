#!/usr/bin/env python3
"""Write evidence/FINGERPRINT.md — the hand-off fingerprint manifest.

The platform can reproduce the package fingerprint and compare it with sibling
deliveries without running the game:

    python evidence/make_fingerprint.py
    python identify.py --json
    python identify.py --compare ../clawhunt-10047
    python solution/tests/cross_check.py --out /tmp/cross-check.txt

This file lists every content file (path + sha256) that feeds the fingerprint
plus the key hashes, so a platform-side collector can diff the manifest.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import identify  # noqa: E402


def main() -> int:
    fp, rows = identify.fingerprint(ROOT)
    key = {rel: identify.sha256_file(ROOT / rel) for rel in identify.KEY_FILES if (ROOT / rel).exists()}
    lines = [
        "# FINGERPRINT — hand-off manifest (ClawHunt #9836, EAVES POST)",
        "",
        "Collection commands (run from the package root; Python 3.10+, stdlib only):",
        "",
        "```bash",
        "python identify.py --json            # fingerprint + key_hashes + content_files",
        "python identify.py --compare ../clawhunt-10047   # per-sibling identity diff",
        "python solution/tests/cross_check.py --out /tmp/cross-check.txt",
        "python evidence/make_fingerprint.py  # regenerate this manifest",
        "```",
        "",
        "Fingerprint = SHA-256 over `<relative path>:<sha256>\\n` for every content file listed below (same rule as `identify.py`; evidence/, reference images under `materials/reference/`, caches and LICENSE* are excluded from the content set; reference images are covered by `materials/SHA256SUMS` and `evidence/sha256sums.txt`).",
        "",
        f"- package: `clawhunt-9836-eaves-post` (task 9836)",
        f"- content files in fingerprint: **{len(rows)}**",
        f"- fingerprint: `{fp}`",
        "",
        "## Key hashes",
        "",
        "| path | sha256 |",
        "| --- | --- |",
    ]
    for rel, digest in key.items():
        lines.append(f"| `{rel}` | `{digest}` |")
    lines += [
        "",
        "## Platform-side comparison",
        "",
        "- 全量/跨批比对由平台侧执行：对每个 `../clawhunt-*` 交付运行 `python identify.py --compare <dir>`，期望 `identical hashes anywhere: 0`；已有实测结果见 `evidence/cross-check.txt`（`identical content files: 0`）。",
        "- 交付物完整性：`evidence/sha256sums.txt` 逐条校验（`F4` 自动校验 ≥25 条）；素材完整性：`materials/SHA256SUMS`。",
        "- 参考图复现：`python materials/render_reference.py --check`（同机哈希一致或 ≤150 像素/Δ≤10 抗锯齿容差）。",
        "",
        "## Content files (path + sha256)",
        "",
    ]
    for rel, digest in rows:
        lines.append(f"- `{rel}` — `{digest}`")
    lines.append("")
    out = ROOT / "evidence" / "FINGERPRINT.md"
    out.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"wrote {out} ({len(rows)} content files, fingerprint {fp[:16]}…)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
