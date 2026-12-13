\# Qərar jurnalı



\## Qərar 1: Vergüllü məbləğləri düzəltdim, atmadım

\- \*\*Seçdim:\*\* `amount` dəyərində vergül varsa (`45,5`), vergülü nöqtəyə çevirib (`45.5`) məbləği cəmə əlavə etdim.

\- \*\*Rədd etdim:\*\* belə sətirləri atmaq və ya 0 saymaq.

\- \*\*Niyə:\*\* mənim datamda 1 184 015 sətirdən 3 473-ü (0,29%) vergüllüdür. Onların məbləği 113 385,89-dur, ümumi cəmin (39 181 522,48) 0,289%-i. Atsaydım, cəm bu qədər az çıxardı. Hər sətir real satışdır, yalnız yazılış formatı fərqlidir.



\## Qərar 2: Saxlama formatı kimi Parquet zstd

\- \*\*Seçdim:\*\* Parquet (zstd sıxışdırma).

\- \*\*Rədd etdim:\*\* CSV, JSONL və Parquet snappy.

\- \*\*Niyə:\*\* mənim datamda zstd faylı 5,81 MB-dır, snappy 9,32 MB, CSV 48,01 MB, JSONL 103,90 MB. `amount` sütununun oxunması Parquet-də 0,02 s, CSV-də 0,16 s, JSONL-də 4,48 s çəkdi. zstd snappy-dən 38% kiçikdir, yazma və oxuma sürəti eynidir. JSONL-i ona görə rədd etdim ki, hər sətirdə sütun adları təkrarlanır və fayl CSV-dən 2,2 dəfə böyükdür.



\## Qərar 3: Oxuyarkən amount-u əvvəl mətn kimi götürdüm

\- \*\*Seçdim:\*\* pandas-da `dtype={"amount": str}`, DuckDB-də `all\_varchar=true`, sonra vergülü nöqtəyə çevirib ədədə çevirmək.

\- \*\*Rədd etdim:\*\* tipləri avtomatik təxmin etdirmək.

\- \*\*Niyə:\*\* 3 473 vergüllü dəyər olduğu üçün həm pandas, həm DuckDB `amount`-u mətn (str / VARCHAR) təxmin etdi. Avtomatik tipə güvənsəydim, cəm hesablaya bilməzdim və ya səssiz səhv alardım. Əvvəl mətn kimi oxuyub özüm çevirəndə üç üsulun nəticəsi eyni çıxdı (24 qrup, cəm 39 181 522,48, fərq 0,0000).



\## Qərar 4: Sətirləri `csv` modulu ilə oxudum, `split(",")` ilə yox

\- \*\*Seçdim:\*\* `csv.DictReader`.

\- \*\*Rədd etdim:\*\* hər sətri `line.split(",")` ilə bölmək.

\- \*\*Niyə:\*\* `store` sütununda `Bakı, Nərimanov` dəyəri var və CSV-də dırnaq içində yazılıb. `split(",")` bu dəyəri iki hissəyə bölüb sütunları sürüşdürərdi, `csv` modulu isə dırnaq içindəki vergülü ayırıcı saymır. Yoxlama: nəticədə 24 qrup (6 kateqoriya × 4 mağaza) çıxdı.



\## Qərar 5: Yaddaşı iki üsulla ölçdüm

\- \*\*Seçdim:\*\* hər üsulu ayrıca prosesdə işlətmək və həm `tracemalloc`, həm `psutil` (prosesin real maksimumu) ilə ölçmək.

\- \*\*Rədd etdim:\*\* yalnız `tracemalloc` ilə ölçmək.

\- \*\*Niyə:\*\* DuckDB-də tracemalloc 7,42 MB göstərdi, prosesin real maksimumu isə 106 MB idi, çünki DuckDB yaddaşı Python-dan kənarda ayırır. Bir də tracemalloc proqramı yavaşladır: generator Addım 3-də 12,44 s, tracemalloc-suz isə 3,19 s çəkdi. Ona görə vaxtı yaddaşdan ayrı ölçdüm.

