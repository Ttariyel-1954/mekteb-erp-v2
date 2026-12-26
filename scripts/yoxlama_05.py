#!/usr/bin/env python3
"""Dərs 05 — Git və GitHub: təhlükəsiz yayım yoxlaması.

İstifadə:
    cd ~/mekteb-erp
    .venv/bin/python scripts/yoxlama_05.py

Bu validator yalnız oxuyur; GitHub-a heç nə göndərmir, fayl silmir.
"""

from pathlib import Path
from html.parser import HTMLParser
import os
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
passed = 0
failed = 0


def section(title):
    print("\n" + title)
    print("-" * len(title))


def check(condition, message):
    global passed, failed
    if condition:
        passed += 1
        print(f"  [PASS] {message}")
    else:
        failed += 1
        print(f"  [FAIL] {message}")
    return bool(condition)


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, text=True,
                          capture_output=True)


def html_errors(s):
    class Q(HTMLParser):
        def __init__(self):
            super().__init__()
            self.stack = []
            self.errors = []

        def handle_starttag(self, tag, attrs):
            if tag in ("meta", "link", "br", "img", "hr", "input"):
                return
            self.stack.append(tag)

        def handle_endtag(self, tag):
            if self.stack and self.stack[-1] == tag:
                self.stack.pop()
            else:
                self.errors.append(tag)

    q = Q()
    q.feed(s)
    return q.errors + ["açıq: " + t for t in q.stack]


print("=" * 72)
print("MƏKTƏB ERP — DƏRS 05 YOXLAMASI (Git və GitHub)")
print("=" * 72)

section("1. FAYLLAR VƏ SƏHİFƏ STRUKTURU")
required = [
    "dersler/ders_05.html", "scripts/yoxlama_05.py",
    "scripts/tam_yukleme_yoxlama_05.sh",
    ".github/workflows/sintaksis.yml", "docs/ders05_git_qeydləri.md",
]
for f in required:
    check((ROOT / f).is_file(), f"fayl var: {f}")

page = ROOT / "dersler/ders_05.html"
html = page.read_text(encoding="utf-8")
lines = len(html.splitlines())
check(lines >= 1600, f"Dərs 05 səhifəsi 1600+ sətir (faktiki {lines})")
errs = html_errors(html)
check(not errs, f"HTML balanslıdır (xəta: {len(errs)})")
ids = re.findall(r'<section[^>]+id="([^"]+)"', html)
for sid in ["giris", "qaydalar"] + [f"m{i}" for i in range(10)] + ["sozluk"]:
    check(sid in ids, f"bölmə var: #{sid}")
check("elave-a" in ids, "Əlavə A komanda kartları var")
check(html.count('class="codeblock"') >= 16, "16+ kod bloku var")
check(html.count('class="tests"') == 10, "10 test bloku var")
q_counts = [len(re.findall(r"<li>", m.group(1).split("<details>")[0]))
            for m in re.finditer(r'<div class="tests">(.*?)</div>', html, re.S)]
check(len(q_counts) == 10 and all(n == 5 for n in q_counts),
      f"hər mərhələdə 5 sual, cəmi 50 (faktiki {sum(q_counts)})")
check("unrelated histories" in html and "merge-base" in html,
      "ayrılmış tarixçə anlayışı izah olunub")
check("force-with-lease" in html and "arxiv-2026-12-23" in html,
      "arxiv və nəzarətli force push izah olunub")
check("mekteb-erp-v2" in html and "sintaksis.yml" in html,
      "yeni repo və Actions workflow sənəddədir")

section("2. LİNKLƏR")
bad = []
for value in re.findall(r'(?:href|src)="([^"]+)"', html):
    if value.startswith(("http://", "https://", "#", "mailto:")):
        continue
    if not (page.parent / value).exists():
        bad.append(value)
check(not bad, f"bütün nisbi linklər mövcuddur ({len(bad)} sınıq)")
for v in bad:
    print("    yoxdur:", v)
index = (ROOT / "dersler/index.html").read_text(encoding="utf-8")
check('href="ders_05.html"' in index and "Dərs 05 · hazır" in index,
      "index-də Dərs 05 kartı hazırdır")
d4 = (ROOT / "dersler/ders_04.html").read_text(encoding="utf-8")
check('href="ders_05.html"' in d4, "Dərs 04-də Dərs 05-ə link var")
readme = (ROOT / "README.md").read_text(encoding="utf-8")
check("Dərs 05" in readme, "README Dərs 05-i qeyd edir")

section("3. TƏHLÜKƏSİZLİK VƏ .gitignore")
gi = (ROOT / ".gitignore").read_text(encoding="utf-8")
for needle in [".env", ".venv/", "backups/*", "Git_kursu/", ".Rhistory"]:
    check(needle in gi, f".gitignore-da qayda var: {needle}")
for item in [".env", ".Rhistory", "backups/vm/mekteb_erp.dump"]:
    r = git("check-ignore", "-q", item)
    check(r.returncode == 0, f"Git ignore edir: {item}")

tracked = git("ls-files").stdout.splitlines()
for secretname in [".env", ".Rhistory"]:
    check(secretname not in tracked, f"{secretname} izlənən fayllar arasında deyil")
check(not any("__pycache__" in name for name in tracked), "__pycache__ izlənmir")
check(not any(name.startswith("Git_kursu/") for name in tracked), "Git_kursu izlənmir")

# Secret dəyərini ekrana çap etmədən yoxlayırıq.
secret = None
for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
    if line.startswith("SECRET_KEY="):
        secret = line.split("=", 1)[1].strip().strip('"').strip("'")
check(bool(secret), ".env-də SECRET_KEY var")
if secret:
    check(secret not in html, "SECRET_KEY dəyəri Dərs 05 HTML-ində YOXDUR")
    check(secret not in (ROOT / "README.md").read_text(encoding="utf-8"),
          "SECRET_KEY dəyəri README-də YOXDUR")
    grep = subprocess.run(["git", "grep", "-l", "-F", secret], cwd=ROOT,
                          text=True, capture_output=True)
    check(grep.returncode == 1 and not grep.stdout.strip(),
          "SECRET_KEY heç bir izlənən faylda yoxdur")
    check("Kodlar" in html and "SECRET_KEY" in html,
          "sənəd Kodlar/ SECRET_KEY riskini izah edir (dəyəri yox)")
check(git("diff", "--quiet", "HEAD", "--", "Kodlar").returncode == 0,
      "Kodlar faylı HEAD ilə eynidir — təmiz, secretsiz")

section("4. WORKFLOW VƏ SİNTAKSİS")
wd = (ROOT / ".github/workflows/sintaksis.yml").read_text(encoding="utf-8")
for token in ["pull_request", "push", "compileall", "actions/checkout@v4",
              "actions/setup-python@v5"]:
    check(token in wd, f"workflow-da var: {token}")
r = subprocess.run([sys.executable, "-m", "compileall", "-q", "app", "scripts"],
                   cwd=ROOT, text=True, capture_output=True)
check(r.returncode == 0, "python -m compileall app scripts xətasızdır")

section("5. GIT VƏZİYYƏTİ")
branch = git("branch", "--show-current").stdout.strip()
check(branch in ("main", "feature/d05-paylasim"), f"cari budaq main (faktiki {branch})")
cnt = int(git("rev-list", "--count", "HEAD").stdout.strip())
check(cnt >= 12, f"commit sayı 12+ (faktiki {cnt})")
subj = git("log", "-1", "--format=%s").stdout.strip()
check("Dərs 05" in subj, f"son commit Dərs 05-ə aiddir: {subj}")
status = git("status", "--porcelain").stdout.strip()
check(status == "", "işçi qovluq təmizdir (validator işləyərkən)")
if status:
    print("    " + "\n    ".join(status.splitlines()))

print("\n" + "=" * 72)
print(f"YEKUN NƏTİCƏ: {passed} PASS, {failed} FAIL")
print("=" * 72)
if failed:
    print("Yuxarıdakı [FAIL] sətirlərini düzəldin və skripti yenidən işlədin.")
    sys.exit(1)
print("HƏR ŞEY HAZIRDIR: Dərs 05 — Git və GitHub təhlükəsizlik qaydaları hazırdır.")
sys.exit(0)
