"""把本项目的 md 文件转成便于侧栏阅读的 HTML。
用法：python3 工具/md2html.py 输入.md 输出.html
"""
import sys, re, html, markdown

CSS = """
:root{--bg:#fbf8f1;--fg:#2b2620;--muted:#7a6f60;--line:#e3dccd;--accent:#8a3b12;--note-bg:#f3eee2}
@media (prefers-color-scheme: dark){:root{--bg:#1d1b18;--fg:#e8e1d3;--muted:#a39886;--line:#3a352d;--accent:#e0a070;--note-bg:#27241f}}
body{background:var(--bg);color:var(--fg);font-family:"Noto Serif SC","Source Han Serif SC","Songti SC",serif;
  max-width:46em;margin:0 auto;padding:1.5em 16px 4em;line-height:1.95;font-size:17px}
h1{font-size:1.45em;color:var(--accent);border-bottom:2px solid var(--line);padding-bottom:.3em}
h2{font-size:1.25em;color:var(--accent);margin-top:2.2em;border-left:4px solid var(--accent);padding-left:.5em}
h3{font-size:1.08em;margin-top:1.8em}
p{margin:.7em 0}
.pg{color:var(--muted);font-size:.72em;font-family:sans-serif;vertical-align:super;margin:0 .15em}
.yi{color:var(--accent);background:var(--note-bg);border-radius:3px;padding:0 .15em}
details{background:var(--note-bg);border:1px solid var(--line);border-radius:6px;padding:.4em .9em;margin:1em 0;font-size:.9em}
summary{cursor:pointer;color:var(--muted)}
ul{padding-left:1.3em} li{margin:.25em 0}
code{background:var(--note-bg);padding:0 .25em;border-radius:3px;font-size:.9em}
nav{background:var(--note-bg);border:1px solid var(--line);border-radius:6px;padding:.6em 1em;font-size:.9em}
nav a{color:var(--accent);text-decoration:none;margin-right:.9em;white-space:nowrap}
table{border-collapse:collapse} td,th{border:1px solid var(--line);padding:.2em .5em}
"""

def convert(src, title=None):
    text = open(src, encoding="utf-8").read()
    # python-markdown 嵌套列表需 4 空格缩进
    text = re.sub(r"^((?:  )+)(?=[-*] |\d+\. )", lambda m: "    " * (len(m.group(1)) // 2), text, flags=re.M)
    body = markdown.markdown(text, extensions=["tables", "toc", "md_in_html"])
    # 页码与存疑字的样式
    body = re.sub(r"(?<!<code>)〔(p\d+)〕", r'<span class="pg">\1</span>', body)
    body = re.sub(r"(?<!<code>)【([^】]*)】", r'<span class="yi">【\1】</span>', body)
    # details 内的 markdown 列表（md_in_html 未处理时）
    body = re.sub(r"<details><summary>(.*?)</summary>\s*(.*?)</details>",
                  lambda m: "<details><summary>%s</summary>%s</details>" % (
                      m.group(1), markdown.markdown(html.unescape(re.sub(r"</?p>", "\n", m.group(2))))),
                  body, flags=re.S)
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
    nav = ""
    if len(heads) > 2:
        nav = "<nav>" + "".join('<a href="#%s">%s</a>' % h for h in heads) + "</nav>"
    t = title or re.search(r"^# (.+)$", text, re.M).group(1)
    body = body.replace("</h1>", "</h1>" + nav, 1)
    return ('<!doctype html><html lang="zh"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{html.escape(t)}</title><style>{CSS}</style></head><body>{body}</body></html>")

if __name__ == "__main__":
    open(sys.argv[2], "w", encoding="utf-8").write(convert(sys.argv[1]))
