"""把个人简介里的照片换成一寸证件照。

一次性脚本：由 .github/workflows/apply-profile-photo.yml 触发。
- 下载一寸照，压到 600x840 后存为 assets/img/photo-id.jpg
- 删除旧的 assets/img/photo-2026-09.jpg
- 对 index.html / assets/css/style.css 做锚点式精确替换，并用 sha256 校验
幂等：文件已是目标内容时直接跳过。
"""

import hashlib
import io
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]

PHOTO_URL = (
    "https://img2024.cnblogs.com/blog/1088037/202610/"
    "1088037-20261009105855364-842581825.jpg"
)
PHOTO_PATH = "assets/img/photo-id.jpg"
PHOTO_SIZE = (600, 840)
REMOVE = ["assets/img/photo-2026-09.jpg"]

PATCH = {'index.html': {'edits': [{'old': '                src="assets/img/photo-2026-09.jpg"\n                alt="郭军 2026 年 9 月于辽宁大学崇山校区的近照"\n', 'new': '                src="assets/img/photo-id.jpg"\n                alt="郭军的证件照（一寸照，2026 年 10 月）"\n'}, {'old': '                width="1024"\n                height="1366"\n', 'new': '                width="600"\n                height="840"\n'}, {'old': '                2026 年 9 月 · 辽宁大学崇山校区<br />\n                <a href="https://www.cnblogs.com/xyz/p/23927705" target="_blank" rel="noopener"\n                  >出自博客园随笔</a\n', 'new': '                一寸照 · 2026 年 10 月<br />\n                <a href="https://www.cnblogs.com/xyz/p/23234843" target="_blank" rel="noopener"\n                  >拍摄于辽宁大学科技园对面摄像馆</a\n'}], 'sha256': '96815b2ba9c1005ef2d99177733707728173c8072e0cb39fcb67e559390f192f'}, 'assets/css/style.css': {'edits': [{'old': '  aspect-ratio: 3 / 4;\n  object-fit: cover;\n  object-position: center 22%;\n', 'new': ''}], 'sha256': 'cb926ae5b36fe2e0b6d1930de78cb9547e83110441cdf1a0544bf98cda3d1881'}}


def fetch_photo():
    from PIL import Image

    dest = ROOT / PHOTO_PATH
    req = urllib.request.Request(
        PHOTO_URL,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/120 Safari/537.36"
            )
        },
    )
    with urllib.request.urlopen(req, timeout=90) as resp:
        raw = resp.read()
    if not raw.startswith(b"\xff\xd8") or len(raw) < 20000:
        sys.exit(f"downloaded file is not a valid JPEG ({len(raw)} bytes)")
    im = Image.open(io.BytesIO(raw)).convert("RGB").resize(PHOTO_SIZE, Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=90, optimize=True, progressive=True)
    data = buf.getvalue()
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.read_bytes() == data:
        print(f"{PHOTO_PATH}: already up to date")
    else:
        dest.write_bytes(data)
        print(f"{PHOTO_PATH}: saved {len(data)} bytes ({PHOTO_SIZE[0]}x{PHOTO_SIZE[1]})")
    for rel in REMOVE:
        old = ROOT / rel
        if old.exists():
            old.unlink()
            print(f"{rel}: removed")


def apply_file(rel, spec):
    path = ROOT / rel
    text = path.read_text(encoding="utf-8")
    target_sha = spec["sha256"]

    if hashlib.sha256(text.encode("utf-8")).hexdigest() == target_sha:
        print(f"{rel}: already up to date")
        return

    for edit in spec["edits"]:
        old, new = edit["old"], edit["new"]
        n = text.count(old)
        if n != 1:
            sys.exit(f"{rel}: anchor matched {n} times, expected 1:\n{old[:120]!r}")
        text = text.replace(old, new, 1)

    got = hashlib.sha256(text.encode("utf-8")).hexdigest()
    if got != target_sha:
        sys.exit(f"{rel}: sha256 mismatch after patch ({got} != {target_sha})")

    path.write_text(text, encoding="utf-8", newline="")
    print(f"{rel}: patched")


def main():
    fetch_photo()
    for rel, spec in PATCH.items():
        apply_file(rel, spec)


if __name__ == "__main__":
    main()
