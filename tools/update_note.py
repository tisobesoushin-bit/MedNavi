"""noteの最新記事3件を、トップページ（index.html）の「note」の節に書き込む。

使い方：python3 tools/update_note.py
- https://note.com/go_with_doctor/rss を読み、<!-- NOTE:START --> と <!-- NOTE:END --> の間を書き換える
- 記事が変わっていなければ何もしない（終了コード 0、"no change" と表示）
- 画像は note の配信サーバーの画像をそのまま表示する（サイトには保存しない）
"""
import html
import pathlib
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

FEED = "https://note.com/go_with_doctor/rss"
COUNT = 3
PAGE = pathlib.Path(__file__).resolve().parent.parent / "index.html"
START, END = "<!-- NOTE:START -->", "<!-- NOTE:END -->"
MEDIA = "{http://search.yahoo.com/mrss/}thumbnail"


def fetch_items():
    req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0 (site-updater)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    items = []
    for it in root.iter("item"):
        link = (it.findtext("link") or "").strip()
        title = (it.findtext("title") or "").strip()
        if not link.startswith("https://note.com/") or not title:
            continue
        thumb = (it.findtext(MEDIA) or "").strip()
        if thumb and not thumb.startswith("https://assets.st-note.com/"):
            thumb = ""
        date = parsedate_to_datetime(it.findtext("pubDate")).strftime("%Y.%m.%d")
        items.append({"link": link, "title": title, "thumb": thumb, "date": date})
        if len(items) == COUNT:
            break
    return items


def render(items):
    out = [START]
    for x in items:
        img = (f'<img src="{html.escape(x["thumb"])}" alt="" width="800" height="418" loading="lazy">'
               if x["thumb"] else '<span class="ph" aria-hidden="true">note</span>')
        out.append(
            f'      <a class="note-card rv" href="{html.escape(x["link"])}" target="_blank" rel="noopener">'
            f'<span class="pic">{img}</span>'
            f'<span class="body"><span class="date">{x["date"]}</span>'
            f'<span class="ttl">{html.escape(x["title"])}</span></span></a>'
        )
    out.append("      " + END)
    return "\n".join(out)


def main():
    items = fetch_items()
    if not items:
        print("記事を読み取れませんでした。ページは変えません。", file=sys.stderr)
        return 1
    page = PAGE.read_text(encoding="utf-8")
    pat = re.compile(re.escape(START) + ".*?" + re.escape(END), re.S)
    if not pat.search(page):
        print("index.html に NOTE:START / NOTE:END の目印がありません。", file=sys.stderr)
        return 1
    new = pat.sub(lambda m: render(items), page, count=1)
    if new == page:
        print("no change")
        return 0
    PAGE.write_text(new, encoding="utf-8")
    for x in items:
        print(x["date"], x["title"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
