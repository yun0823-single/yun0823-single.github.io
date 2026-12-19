# -*- coding: utf-8 -*-
"""按 people.json 里每个人生成一张独立的树页面。

每人一个文件、一个链接，改谁的只影响谁，互不干扰。
输出到仓库根目录 to/<slug>.html。
"""
import json
import pathlib
import re
import urllib.parse
import urllib.request

BASE = "https://raw.githubusercontent.com/yixi0721/Christmas-tree/main/"

SRC = {
    "rose": "玫瑰星愿.html",
    "ice": "冰晶回旋.html",
    "fir": "平安夜灯火.html",
}


def fetch(key: str, cache: dict) -> str:
    if key not in cache:
        with urllib.request.urlopen(BASE + urllib.parse.quote(SRC[key]), timeout=60) as r:
            cache[key] = r.read().decode("utf-8")
    return cache[key]


def esc(text: str) -> str:
    """模板字符串里反引号、反斜杠、${ 都要转义。"""
    return text.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")


def main() -> None:
    root = pathlib.Path(__file__).resolve().parents[2]
    people = json.loads((root / "people.json").read_text(encoding="utf-8"))
    out = root / "to"
    out.mkdir(exist_ok=True)
    cache: dict = {}
    for p in people:
        slug = p["slug"].strip()
        key = p["tree"].strip()
        if key not in SRC:
            raise SystemExit(f"{slug}: tree 只能是 rose / ice / fir")
        if not re.fullmatch(r"[a-z0-9-]{3,40}", slug):
            raise SystemExit(f"{slug}: slug 只能用小写字母、数字、短横线")
        html = fetch(key, cache)
        letter = esc(p["letter"].strip("\n"))
        new, hits = re.subn(
            r"letter: `[\s\S]*?`", lambda m: "letter: `" + letter + "`", html, count=1
        )
        if hits != 1:
            raise SystemExit(f"{slug}: 没找到 letter 字段，原文件可能变了")
        (out / f"{slug}.html").write_text(new, encoding="utf-8")
        print(f"to/{slug}.html  {key}  {len(new.encode('utf-8'))} bytes")


if __name__ == "__main__":
    main()
