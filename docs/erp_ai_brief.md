# Məktəb ERP-si seçimi üçün universal AI brifi

Bu brif müxtəlif AI modellərinə **eyni giriş** vermək və nəticələri
müqayisə etmək üçün hazırlanıb. Məqsəd marketinq mətni deyil, qərar
qəbul etməyə yararlı, sübuta əsaslanan təhlükəsizlik/hüquq/qiymət
müqayisəsi almaqdır.

## Necə istifadə etməli?

1. **[erp_ai_brief_prompt.txt](erp_ai_brief_prompt.txt)** faylının bütün
   mətnini kopyalayıb 3–5 fərqli, internetə çıxışı olan AI-yə verin.
   Hamısına **eyni mətni** verin.
2. Cavabları 4 səhifədən uzun olmayan eyni formatda alın. Model
   mənbələri göstərmirsə, həmin rəqəmə/iddiaya etibar etməyin.
3. Cavabları **[erp_ai_brief_compare.txt](erp_ai_brief_compare.txt)** ilə
   ayrıca AI-yə (və ya özünüz cədvələ) verin.
4. Qərar verməzdən əvvəl: “Təhsil haqqında”, “Ümumi təhsil haqqında”,
   “Fərdi məlumatlar haqqında” qanunların son redaksiyasını və
   məlumatların saxlanması qaydalarını hüquqşünasla yoxlayın.
   Bu brif hüquqi rəy deyil.

## Nə üçün bu qədər qısa?

Brifdə yalnız **qiymətləndirməni dəyişən** tələblər var: ehtiyac
çərçivəsi, Azərbaycan qanunvericiliyi, beynəlxalq benchmarks, təhlükəsizlik,
məlumat suverenliyi, 5 illik TCO, risklər və pilot. Brifdə hər sual
müqayisə cədvəlinə çevrilə bilir; cavablar “bəyəndim” hissi ilə deyil,
eyni meyarla ölçülür.

## Cavabda axtarılacaq 5 əlamət

- Hər hüquq iddiası yanında **rəsmi mənbə və tarix** var.
- “Qanun tələb edir” ilə “yaxşı təcrübədir” ayrılır.
- Təxmini xərclər AZN aralığında və **5 illik TCO** kimi verilib.
- Məlumat sahibliyi, ixrac və təchizatçıdan asılılıq açıq yazılıb.
- Cavab “nə vaxt bu variantdan imtina etməli” sualına cavab verir.

## Nümunə məktəb konteksti

- 1 məktəb: ~1 000 şagird, 64 müəllim, 40 sinif, Azərbaycan dili
- Mövcud prototip: Flask, PostgreSQL, React/Vite, Gunicorn/Nginx, HTTPS
- Kiçik komanda, məhdud büdcə; təhlükəsizlik və davamlılıq prioritetdir

## İstinad bazası (rəsmi və beynəlxalq)

- [“Təhsil haqqında” Qanun](https://frameworks.e-qanun.az/18/c_f_18343.html) — 19 iyun 2009
- [“Ümumi təhsil haqqında” Qanuna 2026 dəyişiklikləri](https://president.az/az/articles/view/71309) — rəsmi mətn/baxış
- [“Fərdi məlumatlar haqqında” Qanun](https://frameworks.e-qanun.az/19/c_f_19675.html)
- [“Uşaq hüquqları haqqında” Qanun](https://frameworks.e-qanun.az/3/c_f_3292.html)
- [“Elektron imza və elektron sənəd haqqında” Qanun](https://frameworks.e-qanun.az/5/c_f_5916.html)
- [UK: Data protection in schools](https://www.gov.uk/guidance/data-protection-in-schools)
- [UK: Procuring educational technology](https://www.gov.uk/guidance/data-protection-in-schools/procuring-educational-technology-edtech)
- [UNESCO: Guidance for generative AI in education and research](https://unesco.org/en/articles/guidance-generative-ai-education-and-research)
- [OECD: digital education ecosystems and governance](https://www.oecd.org/content/dam/oecd/en/publications/reports/2023/12/country-digital-education-ecosystems-and-governance_5d74ae40/906134d4-en.pdf)

> Qeyd: hüquqi mətnlər dəyişir. Brifdəki “2026-cı ilə qədərki son
> redaksiya” yoxlaması bu sənədin tarixinə (28 dekabr 2026) aid qərar
> qaydasıdır; təqdimatdan əvvəl yenidən baxın.
