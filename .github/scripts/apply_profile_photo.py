"""把 cnblogs 上的个人近照与配套的 HTML/CSS 改动落地到站点。

一次性脚本：由 .github/workflows/apply-profile-photo.yml 触发。
- 下载照片到 assets/img/photo-2026-09.jpg
- 对 index.html / assets/css/style.css 执行锚点式精确替换
- 用 sha256 校验替换结果，任何不一致都会让 workflow 失败（不产生错误提交）
幂等：若文件已经是目标内容，直接退出。
"""

import hashlib
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]

PHOTO_URL = (
    "https://img2024.cnblogs.com/blog/1088037/202612/"
    "1088037-20261210094507057-890243684.jpg"
)
PHOTO_PATH = "assets/img/photo-2026-09.jpg"

PATCH = {'index.html': {'edits': [{'old': '          </h2>\n          <div class="card">\n            <ul style="margin: 0; padding-left: 1.25em">\n', 'new': '          </h2>\n          <div class="card profile-card">\n            <figure class="profile-photo">\n              <img\n                src="assets/img/photo-2026-09.jpg"\n                alt="郭军 2026 年 9 月于辽宁大学崇山校区的近照"\n                loading="lazy"\n                width="1024"\n                height="1366"\n              />\n              <figcaption>\n                2026 年 9 月 · 辽宁大学崇山校区<br />\n                <a href="https://www.cnblogs.com/xyz/p/23927705" target="_blank" rel="noopener"\n                  >出自博客园随笔</a\n                >\n              </figcaption>\n            </figure>\n            <ul style="margin: 0; padding-left: 1.25em">\n'}], 'sha256': 'ca0d6783263a457f4baf75f232f60c092e00ade353d4efe629350277fc571d67'}, 'assets/css/style.css': {'edits': [{'old': '\n/* -------------------------------------------------------------- 论文列表 --- */\n', 'new': '\n/* ------------------------------------------------------- 个人简介 + 照片 --- */\n\n.profile-card {\n  display: grid;\n  grid-template-columns: 214px minmax(0, 1fr);\n  gap: 26px;\n  align-items: start;\n}\n\n.profile-photo {\n  margin: 0;\n}\n\n.profile-photo img {\n  display: block;\n  width: 100%;\n  height: auto;\n  aspect-ratio: 3 / 4;\n  object-fit: cover;\n  object-position: center 22%;\n  border-radius: var(--radius);\n  border: 1px solid var(--border-muted);\n  background-color: var(--canvas-subtle);\n}\n\n.profile-photo figcaption {\n  margin-top: 10px;\n  font-size: 12.5px;\n  line-height: 1.6;\n  color: var(--fg-muted);\n}\n\n.profile-photo figcaption a {\n  color: var(--accent);\n  text-decoration: none;\n}\n\n.profile-photo figcaption a:hover {\n  text-decoration: underline;\n}\n\n.profile-card ul {\n  margin: 0;\n  padding-left: 1.25em;\n}\n\n.profile-card li + li {\n  margin-top: 10px;\n}\n\n/* -------------------------------------------------------------- 论文列表 --- */\n'}, {'old': '\n  .pub-year {\n', 'new': '\n  .profile-card {\n    grid-template-columns: minmax(0, 1fr);\n    gap: 20px;\n  }\n\n  .profile-photo {\n    max-width: 220px;\n    margin: 0 auto;\n  }\n\n  .profile-photo figcaption {\n    text-align: center;\n  }\n\n  .pub-year {\n'}], 'sha256': 'a95f93a308b5b3c768bb5dc9bc7dcdd35db7b6bc235e9afb5938ee42a76556a9'}}


def apply_file(rel, spec):
    path = ROOT / rel
    text = path.read_text(encoding="utf-8")
    target_sha = spec["sha256"]

    if hashlib.sha256(text.encode("utf-8")).hexdigest() == target_sha:
        print(f"{rel}: already up to date")
        return False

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
    return True


def fetch_photo():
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
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()
    if not data.startswith(b"\xff\xd8") or len(data) < 20000:
        sys.exit(f"downloaded file is not a valid JPEG ({len(data)} bytes)")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.read_bytes() == data:
        print(f"{PHOTO_PATH}: already up to date")
        return False
    dest.write_bytes(data)
    print(f"{PHOTO_PATH}: saved {len(data)} bytes")
    return True


def main():
    changed = fetch_photo()
    for rel, spec in PATCH.items():
        changed = apply_file(rel, spec) or changed
    print("changed" if changed else "nothing to do")


if __name__ == "__main__":
    main()
