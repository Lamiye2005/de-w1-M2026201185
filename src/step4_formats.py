import os
import statistics
import time

import pandas as pd

CSV = "sales_2026201185.csv"
RUNS = 3

CLEAN_CSV = "out_clean.csv"
JSONL = "out.jsonl"
SNAPPY = "out_snappy.parquet"
ZSTD = "out_zstd.parquet"


def mean_time(fn, runs=RUNS):
    """Funksiyanı 3 dəfə işlədir, ortalama müddəti qaytarır."""
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        fn()
        times.append(time.perf_counter() - t0)
    return statistics.mean(times)


def size_mb(path):
    return os.path.getsize(path) / 1024 / 1024


# Datanı bir dəfə oxuyub təmizləyirik (bu hissə ölçülmür).
# amount sütununda "45,5" kimi dəyərlər var, ona görə əvvəl mətn kimi oxuyuruq.
df = pd.read_csv(CSV, dtype={"amount": str})
df["amount"] = df["amount"].str.replace(",", ".", regex=False).astype(float)

# (ad, fayl, yazma, tam oxuma, yalnız amount oxuma)
formats = [
    ("CSV (clean)", CLEAN_CSV,
     lambda: df.to_csv(CLEAN_CSV, index=False),
     lambda: pd.read_csv(CLEAN_CSV),
     lambda: pd.read_csv(CLEAN_CSV, usecols=["amount"])),
    ("JSONL", JSONL,
     lambda: df.to_json(JSONL, orient="records", lines=True, force_ascii=False),
     lambda: pd.read_json(JSONL, lines=True),
     lambda: pd.read_json(JSONL, lines=True)[["amount"]]),
    ("Parquet snappy", SNAPPY,
     lambda: df.to_parquet(SNAPPY, engine="pyarrow", compression="snappy"),
     lambda: pd.read_parquet(SNAPPY),
     lambda: pd.read_parquet(SNAPPY, columns=["amount"])),
    ("Parquet zstd", ZSTD,
     lambda: df.to_parquet(ZSTD, engine="pyarrow", compression="zstd"),
     lambda: pd.read_parquet(ZSTD),
     lambda: pd.read_parquet(ZSTD, columns=["amount"])),
]

print(f"Original CSV size: {size_mb(CSV):.2f} MB")
print()
print("| Format | Size MB | Write s | Read all s | Read amount s |")
print("|---|---|---|---|---|")
for name, path, write, read_all, read_amount in formats:
    w = mean_time(write)          # yazır (fayl yaranır)
    s = size_mb(path)
    r = mean_time(read_all)
    a = mean_time(read_amount)
    print(f"| {name} | {s:.2f} | {w:.2f} | {r:.2f} | {a:.2f} |")