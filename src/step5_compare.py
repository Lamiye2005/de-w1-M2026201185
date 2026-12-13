import json
import subprocess
import sys
import time
import tracemalloc

PATH = "sales_2026201185.csv"


def run_generator():
    from step3_generator import aggregate
    totals, _, _ = aggregate(PATH)
    return totals


def run_pandas():
    import pandas as pd
    result = {}
    for chunk in pd.read_csv(PATH, chunksize=200_000, dtype={"amount": str}):
        chunk["amount"] = chunk["amount"].str.replace(",", ".", regex=False).astype(float)
        sums = chunk.groupby(["category", "store"])["amount"].sum()
        for key, value in sums.items():
            result[key] = result.get(key, 0.0) + float(value)
    return result


def run_duckdb():
    import duckdb
    rows = duckdb.sql(f"""
        SELECT category, store,
               SUM(CAST(REPLACE(amount, ',', '.') AS DOUBLE)) AS total
        FROM read_csv('{PATH}', header=true, all_varchar=true)
        GROUP BY category, store
    """).fetchall()
    return {(c, s): v for c, s, v in rows}


METHODS = {"generator": run_generator, "pandas": run_pandas, "duckdb": run_duckdb}


def worker(method, mode):
    """Bir üsulu ayrıca prosesdə işlədir və nəticəni JSON-a yazır."""
    out = {"method": method, "mode": mode}
    if mode == "trace":
        tracemalloc.start()
    t0 = time.perf_counter()
    totals = METHODS[method]()
    out["seconds"] = time.perf_counter() - t0
    if mode == "trace":
        out["tracemalloc_peak_mb"] = tracemalloc.get_traced_memory()[1] / 1024 / 1024
    else:
        import psutil
        out["peak_working_set_mb"] = psutil.Process().memory_info().peak_wset / 1024 / 1024
        out["totals"] = {f"{c}|{s}": round(float(v), 2) for (c, s), v in totals.items()}
    with open(f"result_{method}_{mode}.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)


def driver():
    res = {}
    for method in METHODS:
        for mode in ("time", "trace"):
            print(f"running {method} ({mode}) ...", flush=True)
            subprocess.run([sys.executable, "-X", "utf8", __file__, method, mode], check=True)
            with open(f"result_{method}_{mode}.json", encoding="utf-8") as f:
                res[(method, mode)] = json.load(f)

    print()
    print("| Method | Time s | Process peak MB | tracemalloc peak MB |")
    print("|---|---|---|---|")
    for m in METHODS:
        t, tr = res[(m, "time")], res[(m, "trace")]
        print(f"| {m} | {t['seconds']:.2f} | {t['peak_working_set_mb']:.0f} | {tr['tracemalloc_peak_mb']:.2f} |")

    print()
    base = res[("generator", "time")]["totals"]
    for m in METHODS:
        tot = res[(m, "time")]["totals"]
        same_keys = set(tot) == set(base)
        max_diff = max(abs(tot[k] - base[k]) for k in base)
        print(f"{m}: groups={len(tot)}, grand total={sum(tot.values()):.2f}, "
              f"same groups as generator={same_keys}, max group difference={max_diff:.4f}")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        worker(sys.argv[1], sys.argv[2])
    else:
        driver()