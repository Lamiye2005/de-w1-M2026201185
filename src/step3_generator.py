import csv
import json
import time
import tracemalloc
from collections import defaultdict

PATH = "sales_2026201185.csv"


def read_rows(path):
    """Generator: faylı sətir-sətir oxuyur, hamısını yaddaşa yükləmir."""
    with open(path, encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def aggregate(path):
    totals = defaultdict(float)
    bad_count = 0      # ədədə çevrilməyən sətirlərin sayı
    bad_sum = 0.0      # onların düzəldilmiş məbləğlərinin cəmi
    for row in read_rows(path):
        raw = row["amount"]
        try:
            amount = float(raw)
        except ValueError:
            bad_count += 1
            amount = float(raw.replace(",", "."))   # 45,5 -> 45.5
            bad_sum += amount
        totals[(row["category"], row["store"])] += amount
    return totals, bad_count, bad_sum


if __name__ == "__main__":
    tracemalloc.start()
    t0 = time.perf_counter()
    totals, bad_count, bad_sum = aggregate(PATH)
    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    grand = sum(totals.values())
    print(f"Ümumi cəm: {grand:.2f}")
    print(f"Vergüllü (çevrilməyən) sətir sayı: {bad_count}")
    print(f"Onların məbləği: {bad_sum:.2f} ({bad_sum / grand * 100:.3f}% ümumi cəmdən)")
    print(f"Maks. yaddaş: {peak / 1024 / 1024:.2f} MB")
    print(f"Müddət: {elapsed:.2f} s")
    for key in sorted(totals):
        print(key, round(totals[key], 2))

    with open("totals_generator.json", "w", encoding="utf-8") as f:
        json.dump({f"{c}|{s}": round(v, 2) for (c, s), v in totals.items()},
                  f, ensure_ascii=False, indent=1)