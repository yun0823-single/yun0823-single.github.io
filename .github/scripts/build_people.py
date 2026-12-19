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

# 信长短不一，固定字号会让长信溢出面板、要上下滚。
# 坑 1：信的文字在点开之前就已经写进 DOM 了，面板当时高度为 0，
#        量出来“装得下”，之后就不重试了。
# 坑 2：面板元素会被重建，挂在旧节点上的监听不会再触发。
# 所以：每秒几拍轮询一次，等面板真正有高度（＝已打开）再量，
#      把“字数 + 面板尺寸”当指纹，指纹变了（重开、转屏、改窗口）就重量。
FIT_JS = """
<script>
(function () {
  function fit() {
    var page = document.getElementById("letter-page");
    var copy = document.getElementById("letter-copy");
    if (!page || !copy || !copy.textContent) return;
    copy.style.fontSize = "";
    copy.style.textWrap = "pretty";
    copy.style.wordBreak = "normal";
    var size = parseFloat(getComputedStyle(copy).fontSize) || 17;
    page.scrollTop = 0;
    while (size > 11 && page.scrollHeight > page.clientHeight + 1) {
      size -= 0.4;
      if (size < 11) size = 11;
      copy.style.fontSize = size + "px";
    }
    page.scrollTop = 0;
  }
  var sig = "";
  setInterval(function () {
    var page = document.getElementById("letter-page");
    var copy = document.getElementById("letter-copy");
    if (!page || !copy) return;
    if (!page.clientHeight) return;
    var now = (copy.textContent || "").length + "|" + page.clientHeight + "|" + page.clientWidth;
    if (now === sig) return;
    sig = now;
    fit();
  }, 400);
  window.addEventListener("resize", function () { sig = ""; });
  window.addEventListener("orientationchange", function () { sig = ""; });
  window.__fitLetter = fit;
})();
</script>
"""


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
        if "</body>" not in new:
            raise SystemExit(f"{slug}: 页面结构变了，没有 </body>")
        new = new.replace("</body>", FIT_JS + "</body>", 1)
        (out / f"{slug}.html").write_text(new, encoding="utf-8")
        print(f"to/{slug}.html  {key}  {len(new.encode('utf-8'))} bytes")


if __name__ == "__main__":
    main()
