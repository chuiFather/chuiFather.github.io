"""사이트 점검: 내부 링크·그림·앵커가 실제로 있는지, 처리방침·확률 본문이 지난 커밋과 같은 글인지.
python3 tools/check_site.py"""
import glob
import os
import re
import subprocess
import sys
from html import unescape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
pages = {p.replace("\\", "/"): open(p, encoding="utf-8").read() for p in glob.glob("**/index.html", recursive=True)}
bad = []
for p, s in pages.items():
    urls = re.findall(r'(?:href|src)="(/[^"]*|#[^"]*)"', s) + re.findall(r"url\((/[^)]+)\)", s) + re.findall(r'(?:href|content)="https://chuifather\.github\.io(/[^"]*)"', s)
    for u in set(urls):
        path, _, anchor = unescape(u).split("?")[0].partition("#")
        target = p if not path else path.lstrip("/") + ("index.html" if path.endswith("/") else "")
        if not os.path.exists(target):
            bad.append(f"{p}: 없는 주소 {u}")
        elif anchor and f'id="{anchor}"' not in pages.get(target, ""):
            bad.append(f"{p}: 없는 앵커 {u}")
    for need in ("<h1", 'rel="canonical"', 'property="og:image"', 'name="description"'):
        if need not in s:
            bad.append(f"{p}: {need} 없음")


def text(s):
    m = re.search(r'<article class="doc">(.*)</article>', s, re.S) or re.search(r"<main[^>]*>(.*)</main>", s, re.S)
    return re.sub(r"\s+", " ", m[1]).strip()


docs = [p for p in pages if re.search(r"(^|/)(privacy|odds)/index\.html$", p)]
for p in docs:
    old = subprocess.run(["git", "show", f"HEAD:{p}"], capture_output=True, encoding="utf-8")
    if old.returncode == 0 and text(old.stdout) != text(pages[p]):
        print("본문 바뀜 (의도한 것인지 확인):", p)
print("\n".join(bad) or f"이상 없음: {len(pages)}쪽 (문서 {len(docs)}쪽)")
sys.exit(bool(bad))
