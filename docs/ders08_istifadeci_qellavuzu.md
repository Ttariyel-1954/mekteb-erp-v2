# Məktəb ERP — istifadəçi bələdçisi (Dərs 08)

## Giriş

- Ünvan: `https://mekteb-erp.local`
- Admin hesabı: `admin` — parol Dərs 03-də təyin edilir. Parolu başqasına verməyin.
- Müəllim hesabı: `muellim01` — yalnız baxış və icazəli səhifələr.
- Çıxış: sağ yuxarıdakı `Çıxış` düyməsi.

## Admin gündəlik işləri

1. Dashboard-da 1000 şagird, 64 müəllim, 40 sinif rəqəmlərini gör.
2. `Şagirdlər` → axtarış (məsələn `Məmməd`) → 50 nəticə.
3. `Şagirdlər` → `Yeni şagird` → məcburi sahələri doldur → Yadda saxla.
4. Şagird sətrində `Bax` → məlumat, valideynlər, davamiyyət, qiymətlər.
5. `Dərs cədvəli` → Sinif 7D, Gün Cümə → Plan 26 / Cədvəldə 26 / Boş 14.
6. `+ Yeni dərs` → fənn təyinatı, gün, saat, otaq seç → Yadda saxla.
7. Dərsi `Redaktə` et və ya `Dərsi sil`.
8. `Çıxış` → login səhifəsi.

## Müəllim nə görür?

- Dashboard, şagird siyahısı, müəllimlər, siniflər, dərs cədvəli.
- Müəllim dərs cədvəlini görür, amma “Yeni dərs” düyməsini və
  redaktə/silmə əməliyyatlarını görmür. Bu, rol icazəsidir.
- Müəllim “Yeni şagird” və şagird redaktəsi edə bilməz.

## Səhv olanda

- “İstifadəçi adı və ya parol səhvdir” → yazını yoxla; Caps Lock;
  admin/müəllim hesabını qarışdırmamaq.
- 403 → bu əməliyyata icazəniz yoxdur.
- 404 → ünvan səhvdir.
- 500/502 → dərhal məsul şəxsə xəbər ver; özünüz DB-də dəyişiklik etməyin.

## Təhlükəsizlik

- Parolu kağızda, chat-da, README-də yazmayın.
- `.env`, `SECRET_KEY`, DB parolu paylaşılmır.
- Kompüterdən ayrılarkən `Çıxış` edin.
