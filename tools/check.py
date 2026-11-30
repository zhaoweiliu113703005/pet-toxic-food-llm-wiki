#!/usr/bin/env python3
"""LLM Wiki lint + 簡報檢查器。

檢查兩段溯源鏈：
  簡報 (slides/index.html) --data-wiki--> Wiki 頁 (wiki/*.md) --[S#]--> 原始筆記 (raw/S#-*.md)

規則
  W1 Wiki 的每個條列/表格列都要有 [S#] 引用
  W2 Wiki 行內的每個數字，都要出現在它引用的 raw 筆記裡
  P1 簡報中含數字的文字，必須位於有 data-wiki 的元素內
  P2 簡報數字必須出現在 data-wiki 指向的 Wiki 頁
  P3 簡報不得出現 conflicts.md「❌ 不採用」區列出的說法
  P4 每個主題 Wiki 頁至少被一張投影片引用（覆蓋率）
  P5 每張投影片都要有標題 (h1/h2)

用法：python3 tools/check.py [--log docs/check-log.md --label "第 N 次"]
"""
import re
import sys
import glob
import os
import datetime
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NUM = re.compile(r"\d+(?:\.\d+)?")
SKIP_WIKI = {"index.md", "sources.md", "conflicts.md"}


def norm(text):
    # 3,500 -> 3500；全形數字不處理（本專案不使用）
    return re.sub(r"(?<=\d),(?=\d{3})", "", text)


def nums(text):
    return set(NUM.findall(norm(text)))


def load_raw():
    raw = {}
    for path in glob.glob(os.path.join(ROOT, "raw", "S*.md")):
        sid = os.path.basename(path).split("-")[0]
        raw[sid] = norm(open(path, encoding="utf-8").read())
    return raw


def check_wiki(raw):
    errors = []
    for path in sorted(glob.glob(os.path.join(ROOT, "wiki", "*.md"))):
        name = os.path.basename(path)
        if name in SKIP_WIKI:
            continue
        for i, line in enumerate(open(path, encoding="utf-8"), 1):
            s = line.strip()
            is_item = s.startswith("- ") or (s.startswith("|") and not re.match(r"^\|[\s\-|]+\|$", s))
            if not is_item:
                continue
            if s.startswith("|") and ("來源" in s and "|" in s and "S" not in s.replace("來源", "")):
                continue  # 表頭
            cites = re.findall(r"S\d+", s)
            if not cites:
                errors.append(("W1", f"wiki/{name}:{i}", "沒有 [S#] 引用", s[:60]))
                continue
            body = re.sub(r"\[S\d+\]", "", s)
            pool = " ".join(raw.get(c, "") for c in cites)
            missing = [n for n in nums(body) if n not in nums(pool)]
            if missing:
                errors.append(("W2", f"wiki/{name}:{i}", f"數字 {missing} 不在引用的 {sorted(set(cites))}", s[:60]))
    return errors


def banned_phrases():
    text = open(os.path.join(ROOT, "wiki", "conflicts.md"), encoding="utf-8").read()
    part = text.split("❌", 1)[1] if "❌" in text else ""
    return [l[2:].strip() for l in part.splitlines() if l.startswith("- ")]


def check_slides():
    errors = []
    html = open(os.path.join(ROOT, "slides", "index.html"), encoding="utf-8").read()
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style"]):
        t.decompose()
    wiki_cache = {}

    def wiki_text(page):
        if page not in wiki_cache:
            p = os.path.join(ROOT, "wiki", page)
            wiki_cache[page] = norm(open(p, encoding="utf-8").read()) if os.path.exists(p) else None
        return wiki_cache[page]

    slides = soup.select("section.slide")
    cited_pages = set()
    for si, sec in enumerate(slides, 1):
        if not sec.find(["h1", "h2"]):
            errors.append(("P5", f"slide {si}", "沒有標題", ""))
        for el in sec.find_all(attrs={"data-wiki": True}):
            for page in el["data-wiki"].split():
                cited_pages.add(page)
                if wiki_text(page) is None:
                    errors.append(("P2", f"slide {si}", f"data-wiki 指向不存在的 {page}", ""))
        # 逐一檢查最小文字區塊
        for el in sec.find_all(["li", "p", "td", "th", "h3", "figcaption", "span", "div", "strong", "b"]):
            if el.find(["li", "p", "td", "th", "h3", "div"]):
                continue  # 只看葉節點區塊
            def visible(t):
                for pa in t.parents:
                    if pa is el:
                        return True
                    if "nocheck" in (pa.get("class") or []):
                        return False
                return True
            text = " ".join(t.strip() for t in el.find_all(string=True) if visible(t)).strip()
            if not NUM.search(text) or el.find_parent(class_="nocheck") or "nocheck" in (el.get("class") or []):
                continue
            holder = el if el.has_attr("data-wiki") else el.find_parent(attrs={"data-wiki": True})
            if holder is None:
                errors.append(("P1", f"slide {si}", "含數字但沒有 data-wiki 溯源", text[:50]))
                continue
            pool = " ".join(wiki_text(p) or "" for p in holder["data-wiki"].split())
            missing = [n for n in nums(text) if n not in nums(pool)]
            if missing:
                errors.append(("P2", f"slide {si}", f"數字 {missing} 不在 {holder['data-wiki']}", text[:50]))
                continue
            # P6 物種-數字配對：句子只講一種動物時，數字必須出現在 Wiki 中「同一行也提到該動物」的地方
            sp = {"狗" for c in ("狗", "🐶") if c in text} | {"貓" for c in ("貓", "🐱") if c in text}
            if len(sp) == 1:
                animal = sp.pop()
                wlines = [l for p in holder["data-wiki"].split() for l in (wiki_text(p) or "").splitlines() if animal in l]
                bad = [n for n in nums(text) if not any(n in nums(l) for l in wlines)]
                if bad:
                    errors.append(("P6", f"slide {si}", f"數字 {bad} 在 Wiki 裡沒有和「{animal}」寫在同一行（物種可能搞混）", text[:50]))
        sec_text = sec.get_text(" ", strip=True)
        for b in banned_phrases():
            if b and b in sec_text:
                errors.append(("P3", f"slide {si}", f"出現被否決的說法「{b}」", ""))
    topics = {os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "wiki", "*.md"))} - SKIP_WIKI
    for t in sorted(topics - cited_pages):
        errors.append(("P4", "slides", f"Wiki 頁 {t} 沒有被任何投影片引用", ""))
    return errors, len(slides), cited_pages


def main():
    raw = load_raw()
    werr = check_wiki(raw)
    perr, n_slides, cited = check_slides()
    errs = werr + perr
    lines = [f"- 原始資料：{len(raw)} 篇；投影片：{n_slides} 張；被引用的 Wiki 頁：{len(cited)}",
             f"- 錯誤數：{len(errs)}（Wiki {len(werr)}、簡報 {len(perr)}）"]
    for code, where, msg, snippet in errs:
        lines.append(f"  - [{code}] {where}：{msg}" + (f"　｜{snippet}" if snippet else ""))
    report = "\n".join(lines)
    print(report)
    if "--log" in sys.argv:
        logpath = os.path.join(ROOT, sys.argv[sys.argv.index("--log") + 1])
        label = sys.argv[sys.argv.index("--label") + 1] if "--label" in sys.argv else "run"
        ts = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")
        with open(logpath, "a", encoding="utf-8") as f:
            f.write(f"\n### {label}（{ts}）\n\n{report}\n")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
