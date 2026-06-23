import os
import re
import pandas as pd

BASE_DIR = "/home/chari/db-benchmark/output"
DATABASES = ["mysql", "cockroachdb", "mongodb"]
WORKLOADS = ["a", "b", "c", "d", "e", "f"]
VOLUMES   = ["low", "high"]
THREADS   = [1, 4, 8, 16]
OPERATIONS = ["READ", "UPDATE", "INSERT", "SCAN", "READ-MODIFY-WRITE"]

def parse_result_file(filepath):
    metrics = {}
    try:
        with open(filepath, "r") as f:
            for line in f:
                line = line.strip()

                # OVERALL
                m = re.match(r'\[OVERALL\], RunTime\(ms\), (.+)', line)
                if m:
                    metrics["runtime_ms"] = float(m.group(1))

                m = re.match(r'\[OVERALL\], Throughput\(ops/sec\), (.+)', line)
                if m:
                    metrics["throughput_ops"] = float(m.group(1))

                # Per operasi
                for op in OPERATIONS:
                    op_key = op.lower().replace("-", "_")

                    m = re.match(rf'\[{op}\], AverageLatency\(us\), (.+)', line)
                    if m:
                        metrics[f"{op_key}_avg_latency_us"] = float(m.group(1))

                    m = re.match(rf'\[{op}\], 95thPercentileLatency\(us\), (.+)', line)
                    if m:
                        metrics[f"{op_key}_p95_latency_us"] = float(m.group(1))

                    m = re.match(rf'\[{op}\], 99thPercentileLatency\(us\), (.+)', line)
                    if m:
                        metrics[f"{op_key}_p99_latency_us"] = float(m.group(1))

                    m = re.match(rf'\[{op}\], Operations, (.+)', line)
                    if m:
                        metrics[f"{op_key}_operations"] = int(m.group(1))

    except Exception as e:
        print(f"ERROR membaca {filepath}: {e}")
    return metrics

# ── Kumpulkan semua data ─────────────────────────────────────
rows = []

for db in DATABASES:
    for workload in WORKLOADS:
        for volume in VOLUMES:
            for thread in THREADS:
                filepath = os.path.join(
                    BASE_DIR, db,
                    f"workload_{workload}",
                    volume,
                    f"threads_{thread}",
                    "result.txt"
                )

                if not os.path.exists(filepath):
                    print(f"FILE TIDAK ADA: {filepath}")
                    continue

                metrics = parse_result_file(filepath)

                row = {
                    "database"  : db,
                    "workload"  : f"workload_{workload}",
                    "volume"    : volume,
                    "threads"   : thread,
                }
                row.update(metrics)
                rows.append(row)

# ── Simpan ke CSV dan Excel ──────────────────────────────────
df = pd.DataFrame(rows)

# Urutkan
df = df.sort_values(["database", "workload", "volume", "threads"]).reset_index(drop=True)

csv_path   = "/home/chari/db-benchmark/analysis/data/results_raw.csv"
excel_path = "/home/chari/db-benchmark/analysis/data/results_raw.xlsx"

df.to_csv(csv_path, index=False)
df.to_excel(excel_path, index=False, sheet_name="Raw Results")

print(f"\nTotal baris data : {len(df)}")
print(f"Kolom tersedia   : {list(df.columns)}")
print(f"\nCSV  tersimpan   : {csv_path}")
print(f"Excel tersimpan  : {excel_path}")
print("\nPreview 5 baris pertama:")
print(df.head().to_string())
