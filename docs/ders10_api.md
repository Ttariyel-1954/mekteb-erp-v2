# Dərs 10 — Real API: React ↔ Flask

Flask tətbiqinə üç read-only JSON endpoint əlavə olundu və React nümunəsində
“Canlı API” səhifəsi yarandı.

## Endpoint-lər

- `GET /api/v1/me` — sessiya, istifadəçi, rol, icazələr
- `GET /api/v1/stats` — aktiv şagird 1000, müəllim 64, sinif 40, valideyn 2000, dərs 1131
- `GET /api/v1/students?q=&status=&class_id=&page=&per_page=` — səhifələnən siyahı. `per_page` maksimum 50.

Bütün endpoint-lər sessiya tələb edir. Girişsiz sorğu redirect yox, JSON 401
qaytarır. `students` üçün əlavə `students.view` icazəsi, yoxdursa 403.

## React

- `frontend_demo/src/api.ts` — fetch wrapper, JSON / 401 yoxlaması
- `frontend_demo/src/pages/LiveApi.tsx` — loading / unauth / error / ok vəziyyətləri
- Naviqasiya: Panel → Canlı API (`#api`)
- Giriş linki: `/login?next=%2Fstatic%2Fdemo-app%2Findex.html%23api`

## Yoxlama

- Anonim `/api/v1/stats` → 401 JSON
- Admin `/api/v1/stats` → 200: 1000 / 64 / 40 / 2000 / 1131
- `q=Məmməd` → 50 nəticə
- `per_page=1000` → 50 nəticəyə kəsilir
- yanlış status → 400
- Playwright: 401 qapısı → admin login → next ilə #api → 5 canlı stat → axtarış
- 22 route = 19 HTML + 3 API

## Validator

- Dərs 10 validatoru: 116 PASS, 0 FAIL
- Dərs 04: 76 PASS; Dərs 09: 100 PASS
