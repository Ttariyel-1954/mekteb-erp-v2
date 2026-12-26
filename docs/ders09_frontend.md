# Dərs 09 — Müasir frontend: React + Vite + TypeScript

Bu dərsdə Flask tətbiqinin yanında ayrıca interaktiv UI nümunəsi qurulur:
7 səhifə, canlı axtarış, yeni/redaktə/silmə modalları, həftəlik dərs cədvəli,
CSV ixracı və qaranlıq tema.

## URL-lər

- Nümunə: `/static/demo-app/index.html` (Flask static; login tələb etmir)
- Dev server: `http://127.0.0.1:5173/` (`cd frontend_demo && pnpm dev`)
- Mənbə: `frontend_demo/`

## Əsas fayllar

- `frontend_demo/src/App.tsx` — state, naviqasiya, CRUD, CSV, tema
- `frontend_demo/src/pages/` — 7 səhifə
- `frontend_demo/src/modals.tsx` — şagird/müəllim/sinif/dərs formaları
- `frontend_demo/src/styles.css` — işıqlı/qaranlıq tema, responsive
- `frontend_demo/scripts/smoke.mjs` — Playwright smoke testi

## Yoxlanmış nəticələr

- `tsc --noEmit` → 0 xəta
- `vite build` → 2255 module, bundle ~286 KB JS + ~43 KB CSS
- Playwright smoke testi:
  - 7 nav, 4 KPI, axtarış
  - yeni şagird, silmə təsdiqi
  - yeni dərs, yeni müəllim, yeni sinif
  - CSV ixracı: `mekteb-erp-sagirdler.csv`
  - qaranlıq tema
- Flask: `/static/demo-app/index.html` → 200

## Qeyd

Bu UI nümunəsi real PostgreSQL bazasına qoşulmur; məlumat
`localStorage`-da saxlanılan sintetik demo datadır. Real API-yə qoşulma
gələcək addımdır.
