#!/usr/bin/env python3
"""Supervivo 공개 법적 페이지(GitHub Pages)를 src/privacy.md, src/terms.md에서 만든다.

    python3 build.py

">"로 시작하는 줄(초안 메모)은 공개 페이지에서 빠진다."""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).parent


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"(?<![\"/>])\b([\w.+-]+@[\w-]+\.[\w.]+)", r'<a href="mailto:\1">\1</a>', text)
    return text


def markdown(md):
    out, para, items, table = [], [], [], []

    def flush():
        nonlocal para, items, table
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
        if table:
            rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in table if not re.match(r"^\|?[\s:|-]+\|?$", r)]
            head, body = rows[0], rows[1:]
            out.append('<div class="table"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table></div>")
        para, items, table = [], [], []

    for line in md.splitlines():
        if line.startswith(">"):
            continue
        if not line.strip():
            flush()
        elif m := re.match(r"^(#{1,4})\s+(.*)", line):
            flush()
            level = len(m.group(1))
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
        elif line.lstrip().startswith("|"):
            if para or items:
                flush()
            table.append(line)
        elif m := re.match(r"^\s*[-*]\s+(.*)", line):
            if para or table:
                flush()
            items.append(m.group(1))
        elif items and line.startswith("  "):
            items[-1] += " " + line.strip()
        else:
            para.append(line.strip())
    flush()
    return "\n".join(out)


PAGE = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
:root {{ color-scheme: light dark; --fg: #1d1b26; --muted: #6d6a7c; --line: #e4e1ee; --accent: #2f6fe4; --bg: #fff; }}
@media (prefers-color-scheme: dark) {{ :root {{ --fg: #ece9f5; --muted: #a39fb4; --line: #2f2b3d; --accent: #7fa8ff; --bg: #15131c; }} }}
body {{ margin: 0; background: var(--bg); color: var(--fg); font: 16px/1.7 -apple-system, BlinkMacSystemFont, "Apple SD Gothic Neo", "Segoe UI", sans-serif; }}
main {{ max-width: 760px; margin: 0 auto; padding: 32px 16px 64px; }}
h1 {{ font-size: 1.7em; line-height: 1.3; }} h2 {{ margin-top: 2em; font-size: 1.25em; border-top: 1px solid var(--line); padding-top: 1em; }}
a {{ color: var(--accent); }} code {{ font-size: .9em; }}
.table {{ overflow-x: auto; }} table {{ border-collapse: collapse; width: 100%; font-size: .9em; }}
th, td {{ border: 1px solid var(--line); padding: 6px 8px; vertical-align: top; text-align: left; }}
nav {{ font-size: .9em; color: var(--muted); }}
</style>
</head>
<body><main>
<nav>{nav}</nav>
{body}
</main></body>
</html>
"""




def build(doc, folder, title, lang="ko"):
    path = ROOT / folder / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    nav = '<a href="' + "../" * len(pathlib.PurePath(folder).parts) + '">Supervivo</a>'
    path.write_text(PAGE.format(lang=lang, title=title, nav=nav, body=markdown((ROOT / "src" / doc).read_text().strip())))
    print("wrote", path.relative_to(ROOT))


build("privacy.md", "privacy", "Supervivo 개인정보 처리방침")
build("terms.md", "terms", "Supervivo 이용 안내")
# 이용약관(2.0.0부터, 한국 App Store). App Store Connect 사용권 계약 칸의 글과 같은 내용
build("eula.md", "eula", "Supervivo 이용약관")
build("en/eula.md", "en/eula", "Supervivo Terms of Use", "en")
build("ja/eula.md", "ja/eula", "Supervivo 利用規約", "ja")
build("zh-Hant/eula.md", "zh-Hant/eula", "Supervivo 使用條款", "zh-Hant")
build("fr/eula.md", "fr/eula", "Conditions d'utilisation de Supervivo", "fr")
build("ja/tokushoho.md", "ja/tokushoho", "特定商取引法に基づく表記", "ja")
# 해외(1.2.0): 영어 처리방침, 독일 Impressum. 문의 양식은 contact/index.html(손으로 쓴 페이지, 받는 서버는 supervivo-contact Worker)
build("en/privacy.md", "en/privacy", "Supervivo Privacy Policy", "en")
build("de/impressum.md", "de/impressum", "Supervivo Impressum", "de")
# 처리방침 번역(2026-11-21). 영어가 원문, 번역본 끝에 "다르면 영어 원문 우선" 줄
TRANSLATIONS = [("ja", "Supervivo プライバシーポリシー"), ("zh-Hant", "Supervivo 隱私權政策"), ("zh-Hans", "Supervivo 隐私政策"),
                ("es", "Política de privacidad de Supervivo"), ("it", "Informativa sulla privacy di Supervivo"),
                ("fr", "Politique de confidentialité de Supervivo"), ("de", "Datenschutzerklärung von Supervivo"),
                ("pt-BR", "Política de Privacidade do Supervivo")]
for code, title in TRANSLATIONS:
    build(f"{code}/privacy.md", f"{code}/privacy", title, code)
# 지금 판(2027-01-01)의 고정 주소. 다음 판을 시행할 때 src/archive/의 파일을 읽게 바꾼다
build("privacy.md", "privacy/2027-01-01", "Supervivo 개인정보 처리방침(2027년 1월 1일 시행)")
build("en/privacy.md", "en/privacy/2027-01-01", "Supervivo Privacy Policy (1 January 2027)", "en")
# 2.0.0 처리방침을 예고했던 주소. 이미 알린 링크라서 지금 판을 보여 준다
OLD = "2027-01-31"
build("privacy.md", f"privacy/{OLD}", "Supervivo 개인정보 처리방침")
for code, title in [("en", "Supervivo Privacy Policy")] + TRANSLATIONS:
    build(f"{code}/privacy.md", f"{code}/privacy/{OLD}", title, code)
build("archive/privacy-2026-12-25.md", "privacy/2026-12-25", "Supervivo 개인정보 처리방침(2026년 12월 25일 시행)")
build("archive/en/privacy-2026-12-25.md", "en/privacy/2026-12-25", "Supervivo Privacy Policy (25 December 2026)", "en")
# 이전 처리방침 보관
build("archive/privacy-2026-12-24.md", "privacy/2026-12-24", "Supervivo 개인정보 처리방침(2026년 12월 24일 시행)")
build("archive/en/privacy-2026-12-24.md", "en/privacy/2026-12-24", "Supervivo Privacy Policy (24 December 2026)", "en")
build("archive/privacy-2026-10-30.md", "privacy/2026-10-30", "Supervivo 개인정보 처리방침(2026년 10월 30일 시행)")
build("archive/en/privacy-2026-11-21.md", "en/privacy/2026-11-21", "Supervivo Privacy Policy (21 November 2026)", "en")
(ROOT / "index.html").write_text(PAGE.format(lang="ko", title="Supervivo", nav="",
    body='<h1>Supervivo</h1><ul><li><a href="privacy/">개인정보 처리방침</a></li><li><a href="terms/">이용 안내</a></li>'
         '<li><a href="eula/">이용약관</a></li>'
         '<li>문의: <a href="mailto:help@devsworker.com">help@devsworker.com</a> · <a href="https://sites.google.com/view/devsworker/%ED%99%88">Devsworker</a></li></ul>'))
