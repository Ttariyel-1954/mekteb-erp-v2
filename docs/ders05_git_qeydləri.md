# Dərs 05 — Git və GitHub qeydləri

- Tarix: 26 dekabr 2026
- Yerli vəziyyət: `main`, 12 commit, 79 izlənən fayl, `origin` yoxdur.
- GitHub: `Ttariyel-1954/mekteb-erp`, 5 köhnə commit (son `258c07f`), 55 fayl, public.
- Yerli və uzaq tarixçələrin ortaq əcdadı yoxdur; adi merge/pull uyğun deyil.
- Töhfə: `arxiv-2026-12-23` arxiv branch-ı ilə köhnə tarixçə saxlanılır.
- Tövsiyə olunan yayım: yeni `mekteb-erp-v2` repo-su; alternativ: arxivdən sonra `--force-with-lease`.
- Gizli məlumat: `Kodlar` faylındakı açar `.env`-dəki `SECRET_KEY` ilə eynidir; fayl `git restore Kodlar` ilə təmizləndi, dəyər `.env`-də qaldı. Dəyər heç bir sənədə yazılmır.
- `.Rhistory` `.gitignore`-a əlavə edildi.
- Sintaksis iş axını: `.github/workflows/sintaksis.yml` (`python -m compileall -q app scripts`).
- Növbəti addım: remote əlavə etmə, fetch, arxiv, yeni repo, Actions, PR, branch protection.
