import duckdb
import pandas as pd
import pyarrow.parquet as pq

# Məsləhət 1: Parquet-in daxili quruluşu
m = pq.ParquetFile("out_zstd.parquet").metadata
print("rows:", m.num_rows, "| row groups:", m.num_row_groups)
col = m.row_group(0).column(3)
print("column:", col.path_in_schema, "| compression:", col.compression)
print("amount min/max in row group 0:", col.statistics.min, col.statistics.max)

# Məsləhət 2: DuckDB və pandas tipləri necə təxmin edir
print()
print("DuckDB types:")
print(duckdb.sql("DESCRIBE SELECT * FROM 'sales_2026201185.csv'"))
print("pandas types:")
print(pd.read_csv("sales_2026201185.csv").dtypes)