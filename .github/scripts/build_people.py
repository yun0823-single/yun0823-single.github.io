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

# 信长不一。行高固定时，长信会溢出开信面板、要上下滚。
# 这里不挂监听（面板元素会被重建，挂上去会失效），改成定时看字数：
# 字数停住不再变（即打字完毕）后，量一次高度，放不下就逐级缩字号，缩到一屏装下。
FIT_JS = """
<script>
(function () {
  function fit() {
    var page = document.getElementById("letter-page");
    var copy = document.getElementById("letter-copy");
    if (!page || !copy || !copy.textContent) return;
    copy.style.fontSize = "";
    page.scrollTop = 0;
    var size = parseFloat(getComputedStyle(copy).fontSize) || 17;
    if (page.scrollHeight <= page.clientHeight + 1) return;
    while (size > 10.5 && page.scrollHeight > page.clientHeight + 1) {
      size -= 0.4;
      if (size < 10.5) size = 10.5;
      copy.style.fontSize = size + "px";
    }
    page.scrollTop = 0;
  }
  var lastLen = -1, stable = 0, doneFor = -1;
  setInterval(function () {
    var c = document.getElementById("letter-copy");
    if (!c) return;
    var n = (c.textContent || "").length;
    if (n > 0 && n === lastLen) { stable += 1; } else { stable = 0; }
    lastLen = n;
    if (stable === 2 && doneFor !== n) { doneFor = n; fit(); }
  }, 700);
  window.addEventListener("resize", function () { doneFor = -1; setTimeout(fit, 300); });
  window.addEventListener("orientationchange", function () { doneFor = -1; setTimeout(fit, 500); });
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
