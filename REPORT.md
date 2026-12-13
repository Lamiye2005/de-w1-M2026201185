# Həftə 1 hesabatı



Tələbə ID: M2026201185 (generator üçün istifadə olunan rəqəm: 2026201185) · Qrup: M656a

Data: sales\_2026201185.csv, 1 184 015 sətir, 48,02 MB, sütunlar: id, category, store, amount, sold\_at.



## (a) Ən səmərəli format



| Format | Ölçü (MB) | Yazma (s) | Tam oxuma (s) | Yalnız amount (s) |

|---|---|---|---|---|

| CSV (təmizlənmiş) | 48,01 | 2,27 | 0,10 | 0,16 |

| JSONL | 103,90 | 2,90 | 4,52 | 4,48 |

| Parquet snappy | 9,32 | 0,49 | 0,09 | 0,02 |

| Parquet zstd | 5,81 | 0,50 | 0,08 | 0,02 |



Hər müddət 3 ölçmənin ortasıdır, mənim kompüterimdə ölçülüb (ilk işləmədə snappy 4,05 s yazma və 6,25 s oxuma göstərmişdi; təkrarda normallaşdı, ona görə ikinci işləmənin nəticələri verilib).



Mənim datamda ən səmərəli format \*\*Parquet zstd\*\*-dir: 5,81 MB, yəni CSV-dən 8,3 dəfə, snappy-dən təxminən 38% kiçikdir, oxuma müddəti eynidir. `amount` sütununu oxumaq 0,02 s çəkir, CSV-də 0,16 s (8 dəfə yavaş), JSONL-də 4,48 s (yüzlərlə dəfə yavaş). JSONL ən pis formatdır: 103,90 MB (CSV-dən 2,2 dəfə böyük), çünki hər sətirdə `"category":`, `"store":` kimi sütun adları təkrarlanır. Parquet isə sütun əsaslıdır, hər sütunun dəyərləri yan-yana yazılır və sıxışdırılır, yalnız lazım olan sütun oxunur.



## (b) store sütununda vergül



`store` sütunundakı `Bakı, Nərimanov` dəyərində vergül var. CSV-də bu dəyər dırnaq içində saxlanılıb, məsələn: `3,aptek,"Bakı, Nərimanov",176.92,2026-07-23`. Oxuyan zaman dırnaq içindəki vergül ayırıcı sayılmır, buna görə sütunlar sürüşmür. Yoxlama: data 6 kateqoriya × 4 mağaza = 24 qrup verdi, yəni "Bakı, Nərimanov" bir mağaza kimi qaldı.



## (c) Ədədə çevrilməyən sətirlər



1 184 015 sətirdən \*\*3 473-ü (0,29%)\*\* `amount` sütununda onluq nöqtə əvəzinə vergül ilə yazılıb (məsələn `45,5`). `float("45,5")` `ValueError` verir. Mən bu sətirləri atmadım: vergülü nöqtəyə çevirib məbləği cəmə əlavə etdim. Bu sətirlərin məbləği \*\*113 385,89\*\*-dur, ümumi cəmin (\*\*39 181 522,48\*\*) \*\*0,289%\*\*-i. Atsaydım, cəm bu qədər az çıxardı. Həm pandas, həm DuckDB `amount`-u mətn tipi (str / VARCHAR) kimi təxmin etdi, səbəb məhz bu sətirlərdir.



## Üç üsulun müqayisəsi



| Üsul | Müddət (s) | Prosesin maks. yaddaşı (MB) | tracemalloc maks. (MB) |

|---|---|---|---|

| Generator | 3,19 | 19 | 0,14 |

| pandas chunk | 2,15 | 130 | 51,27 |

| DuckDB | 3,70 | 106 | 7,42 |



Üç üsulun nəticəsi eynidir: 24 qrup, ümumi cəm 39 181 522,48, qrup fərqi 0,0000. Generator ən az yaddaş işlədir, çünki eyni anda bir sətir yaddaşdadır. pandas ən sürətlidir, amma hər dəfə 200 000 sətirlik chunk saxlayır. tracemalloc DuckDB üçün aldadıcıdır (7,42 MB), çünki DuckDB yaddaşı Python-dan kənarda ayırır; real maksimum 106 MB-dır. Generatorun müddəti Addım 3-də 12,44 s idi, burada 3,19 s: tracemalloc işləyəndə proqram yavaşlayır, bu dəfə vaxt yaddaşdan ayrı ölçülüb.



## Sınadığım məsləhətlər



\- \*\*Faylı açmadan tanımaq:\*\* `Get-Content -TotalCount 5` (head-in əvəzi) ilə ilk sətirlərə baxıb vergüllü `store` və `amount` dəyərlərinin dırnaqda olduğunu kod yazmadan gördüm.

\- \*\*Parquet metadata:\*\* `pyarrow.parquet.ParquetFile(...).metadata` faylın 2 row group-dan ibarət olduğunu, `amount`-un ZSTD ilə sıxışdırıldığını və birinci row group-da min/max-ın 0,2 / 2571,04 olduğunu göstərdi.

\- \*\*DuckDB tip təxmini:\*\* `DESCRIBE SELECT \* FROM '...csv'` `amount`-u VARCHAR, `sold\_at`-i DATE təxmin etdi; pandas `sold\_at`-i mətn saxladı.

