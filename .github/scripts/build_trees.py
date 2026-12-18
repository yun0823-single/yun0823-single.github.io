# -*- coding: utf-8 -*-
"""从原仓库拉取三款页面，注入信件正文，输出到仓库根目录。"""
import pathlib
import re
import urllib.parse
import urllib.request

BASE = "https://raw.githubusercontent.com/yixi0721/Christmas-tree/main/"

MAP = {
    "玫瑰星愿.html": "rose.html",
    "冰晶回旋.html": "ice.html",
    "平安夜灯火.html": "fir.html",
}

LETTERS = {
    "rose.html": """把这一树的粉，先借你一半。

愿你喜欢的人刚好也回头，
愿你的消息不用等太久就有回音，
愿你所有欲言又止的话，
都有人听得懂。

剩下一半留在树上，
明年这个时候，我再来点亮。""",
    "ice.html": """霜花只在最冷的地方才长出来，
所以别急着嫌自己慢。

愿你熬过的那些早八和深夜，
明年都变成拿得出手的东西；
愿你被生活按住的每一次，
都能自己站起来，拍一拍灰。

圣诞快乐。慢慢来，也算数。""",
    "fir.html": """灯火亮起来的时候，
愿你正坐在一群说得上话的人中间。

愿桌上的汤是热的，
愿你的手机响起来，是有人在惦记你；
愿你今年所有没说出口的辛苦，
都有人替你说一句“辛苦了”。

岁岁平安，不是客套。""",
}


def main() -> None:
    root = pathlib.Path(__file__).resolve().parents[2]
    for src, dst in MAP.items():
        url = BASE + urllib.parse.quote(src)
        with urllib.request.urlopen(url, timeout=60) as r:
            html = r.read().decode("utf-8")
        new, hits = re.subn(r"letter: `[\s\S]*?`", "letter: `" + LETTERS[dst] + "`", html, count=1)
        if hits != 1:
            raise SystemExit(f"{dst}: 没找到 letter 字段，原文件可能变了")
        (root / dst).write_text(new, encoding="utf-8")
        print(f"{dst}  {len(new.encode('utf-8'))} bytes")


if __name__ == "__main__":
    main()
