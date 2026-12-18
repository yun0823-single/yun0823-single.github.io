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
    "rose.html": """TO:亲爱的你
圣诞快乐！
但愿这个冬天，
爱与好运同在，
在无法预知的未来里，
我们平安就好。
祝眉目舒展，顺问冬安。""",
    "ice.html": """To：亲爱的你
祝你圣诞快乐呀～
在冬天，在浪漫的圣诞节，该祝你什么呢？祝你有永恒的怦然欢喜，闪闪发光地站在耀眼的明天里，祝你的快乐大于你的烦恼！圣诞老人会在这奇妙的日子里，把爱和奇迹，送给最幸运且勇敢的人。虽然未来仍是未知，
但此时此刻，祝你：
“圣诞快乐”🎄""",
    "fir.html": """TO：亲爱的你

圣诞快乐！

愿冬夜的灯火温柔，
也愿你心底的期待都有回响。
在漫长而未知的岁月里，
不求事事圆满，
只愿你常被爱意包裹，
平安喜乐，自在如常。

祝眉眼温柔，岁岁清欢。""",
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
