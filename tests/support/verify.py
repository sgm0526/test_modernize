"""검증 헬퍼 — 유저에게 보이는 글 · 링크 · JSON 만 꺼낸다(HTML 구조에 기대지 않는다)."""
import re
from html.parser import HTMLParser

_SKIP = {"script", "style", "head", "title", "noscript"}
_BLOCK = {"p", "div", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "br", "tr", "td", "th",
          "section", "article", "nav", "header", "footer", "form", "label", "option", "select", "figure"}


class _Reader(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.links, self._skip = [], [], 0

    def handle_starttag(self, tag, attrs):
        if tag in _SKIP:
            self._skip += 1
        if tag in _BLOCK:
            self.parts.append(" ")
        if tag == "a" and not self._skip:
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)

    def handle_endtag(self, tag):
        if tag in _SKIP and self._skip:
            self._skip -= 1
        if tag in _BLOCK:
            self.parts.append(" ")

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)


def _read(html):
    r = _Reader()
    r.feed(html)
    return r


def visible_text(html):
    """화면에 보이는 글을 공백 하나로 모은다."""
    return re.sub(r"\s+", " ", "".join(_read(html).parts)).strip()


def links(html):
    """화면의 링크 주소를 나온 순서대로(중복 포함) 돌려준다."""
    return _read(html).links


def in_order(text, parts):
    """parts 가 text 안에서 이 순서로 나오는지(중간에 다른 글이 있어도 된다)."""
    pos = 0
    for p in parts:
        i = text.find(p, pos)
        if i < 0:
            return False, p
        pos = i + len(p)
    return True, None


def json_path(data, path):
    """'items.0.meta.type' 같은 점 경로로 JSON 값을 꺼낸다."""
    cur = data
    for key in path.split("."):
        cur = cur[int(key)] if isinstance(cur, list) else cur[key]
    return cur


def subsequence(items, wanted):
    """wanted 가 items 안에서 이 순서로 나오는지(사이에 다른 것이 있어도 된다)."""
    it = iter(items)
    for w in wanted:
        for x in it:
            if x == w:
                break
        else:
            return False, w
    return True, None
