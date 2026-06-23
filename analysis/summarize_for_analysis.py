import pandas as pd
import numpy as np

df = pd.read_csv("/home/chari/db-benchmark/analysis/data/results_raw.csv")

output = []
def p(text=""):
    output.append(text)

# ════════════════════════════════════════════════════════════
p("=" * 70)
p("FASE 5 — ANALISIS & PEMBAHASAN")
p("Penelitian: Perbandingan MySQL, CockroachDB, MongoDB dengan YCSB")
p("=" * 70)

# ════════════════════════════════════════════════════════════
p("\n" + "=" * 70)
p("5A. ANALISIS PER WORKLOAD (thread=4, representatif)")
p("=" * 70)

WORKLOAD_DESC = {
    "workload_a": "Workload A (50% Read / 50% Update) — Session Store",
    "workload_b": "Workload B (95% Read / 5% Update) — Photo Tagging",
    "workload_c": "Workload C (100% Read) — User Profile Cache",
    "workload_d": "Workload D (95% Read / 5% Insert) — User Status",
    "workload_e": "Workload E (95% Scan / 5% Insert) — Threaded Conversation",
    "workload_f": "Workload F (50% Read / 50% RMW) — Read-Modify-Write",
}

subset4 = df[df["threads"] == 4]

for wl in ["workload_a","workload_b","workload_c",
           "workload_d","workload_e","workload_f"]:
    p(f"\n── {WORKLOAD_DESC[wl]} ──")
    for volume in ["low","high"]:
        p(f"\n  [{volume.upper()} VOLUME — {'100K' if volume=='low' else '1M'} records]")
        data = subset4[(subset4["workload"]==wl) & (subset4["volume"]==volume)]
        data = data.sort_values("throughput_ops", ascending=False)
        for _, row in data.iterrows():
            db   = row["database"]
            thr  = row["throughput_ops"]
            r_avg= row.get("read_avg_latency_us", float("nan"))
            r_p95= row.get("read_p95_latency_us", float("nan"))
            r_p99= row.get("read_p99_latency_us", float("nan"))
            p(f"  {db:<15} throughput={thr:>10,.1f} ops/sec  "
              f"read_avg={r_avg:>8.1f}µs  "
              f"p95={r_p95:>8.1f}µs  p99={r_p99:>8.1f}µs")

        # Ranking throughput
        ranked = data.sort_values("throughput_ops", ascending=False)
        dbs    = ranked["database"].tolist()
        vals   = ranked["throughput_ops"].tolist()
        if len(vals) >= 2:
            ratio_1_2 = vals[0]/vals[1] if vals[1] > 0 else float("nan")
            p(f"\n  Ranking: {dbs[0]} > {dbs[1]} > {dbs[2]}")
            p(f"  {dbs[0]} unggul {ratio_1_2:.1f}x dibanding {dbs[1]}")

# ════════════════════════════════════════════════════════════
p("\n\n" + "=" * 70)
p("5B. ANALISIS PENGARUH JUMLAH THREAD TERHADAP THROUGHPUT")
p("=" * 70)

for wl in ["workload_a","workload_b","workload_c",
           "workload_d","workload_e","workload_f"]:
    p(f"\n── {wl.upper()} (High Volume) ──")
    p(f"  {'Database':<15} {'T=1':>10} {'T=4':>10} {'T=8':>10} {'T=16':>10}  Skala(1→16)")
    for db in ["mysql","cockroachdb","mongodb"]:
        vals = []
        for t in [1,4,8,16]:
            row = df[(df["database"]==db)&(df["workload"]==wl)&
                     (df["volume"]=="high")&(df["threads"]==t)]
            vals.append(row["throughput_ops"].values[0]
                        if len(row)>0 else 0)
        skala = vals[3]/vals[0] if vals[0]>0 else float("nan")
        p(f"  {db:<15} {vals[0]:>10,.0f} {vals[1]:>10,.0f} "
          f"{vals[2]:>10,.0f} {vals[3]:>10,.0f}  {skala:.2f}x")

# ════════════════════════════════════════════════════════════
p("\n\n" + "=" * 70)
p("5C. ANALISIS LOW vs HIGH VOLUME (thread=4)")
p("=" * 70)

p(f"\n  {'Database':<15} {'Workload':<12} {'Low(ops/s)':>12} "
  f"{'High(ops/s)':>12} {'Degradasi':>10}")
for wl in ["workload_a","workload_b","workload_c",
           "workload_d","workload_e","workload_f"]:
    for db in ["mysql","cockroachdb","mongodb"]:
        low_row  = df[(df["database"]==db)&(df["workload"]==wl)&
                      (df["volume"]=="low")&(df["threads"]==4)]
        high_row = df[(df["database"]==db)&(df["workload"]==wl)&
                      (df["volume"]=="high")&(df["threads"]==4)]
        if len(low_row)>0 and len(high_row)>0:
            low_v  = low_row["throughput_ops"].values[0]
            high_v = high_row["throughput_ops"].values[0]
            deg    = ((high_v - low_v) / low_v) * 100
            arah   = "↑" if deg > 0 else "↓"
            p(f"  {db:<15} {wl:<12} {low_v:>12,.1f} "
              f"{high_v:>12,.1f} {arah}{abs(deg):>8.1f}%")

# ════════════════════════════════════════════════════════════
p("\n\n" + "=" * 70)
p("5D. PERBANDINGAN DENGAN REF-1 (Pandey 2020: MySQL vs MongoDB)")
p("=" * 70)
p("""
REF-1 melaporkan bahwa pada workload read-heavy (B, C, D):
- MySQL menunjukkan throughput lebih tinggi pada volume rendah
- MongoDB lebih kompetitif pada volume tinggi

HASIL PENELITIAN INI (thread=4):""")

for wl in ["workload_b","workload_c","workload_d"]:
    for volume in ["low","high"]:
        mysql_r = df[(df["database"]=="mysql")&(df["workload"]==wl)&
                     (df["volume"]==volume)&(df["threads"]==4)]
        mongo_r = df[(df["database"]=="mongodb")&(df["workload"]==wl)&
                     (df["volume"]==volume)&(df["threads"]==4)]
        if len(mysql_r)>0 and len(mongo_r)>0:
            mv = mysql_r["throughput_ops"].values[0]
            gv = mongo_r["throughput_ops"].values[0]
            ratio = mv/gv if gv>0 else float("nan")
            pemenang = "MySQL" if mv>gv else "MongoDB"
            p(f"  {wl.upper()} {volume:<4}: MySQL={mv:>8,.1f}  "
              f"MongoDB={gv:>8,.1f}  "
              f"→ {pemenang} unggul {ratio:.2f}x")

p("""
INTERPRETASI vs REF-1:
- Konsisten dengan REF-1: MySQL unggul pada workload read-heavy
  di lingkungan resource-constrained
- Perbedaan: pada high volume, MySQL masih unggul di penelitian ini
  (berbeda dari REF-1 yang melaporkan MongoDB lebih kompetitif di
  high volume) — kemungkinan karena perbedaan infrastruktur:
  Docker dengan innodb_buffer_pool=2GB vs OpenStack VM tanpa batasan
- Kesimpulan: tren umum konsisten, magnitude berbeda karena
  perbedaan infrastruktur (Docker vs OpenStack VM)""")

# ════════════════════════════════════════════════════════════
p("\n\n" + "=" * 70)
p("5E. PERBANDINGAN DENGAN REF-2 (ScyllaDB 2024: CockroachDB benchmark)")
p("=" * 70)
p("""
REF-2 melaporkan CockroachDB pada AWS EC2 i3.4xlarge (122GB RAM):
- Workload A: ~12,000 ops/sec
- Workload B: ~18,000 ops/sec
- Workload C: ~20,000 ops/sec

HASIL PENELITIAN INI — CockroachDB di Docker (3GB RAM, thread=4):""")

for wl in ["workload_a","workload_b","workload_c"]:
    row = df[(df["database"]=="cockroachdb")&(df["workload"]==wl)&
             (df["volume"]=="high")&(df["threads"]==4)]
    if len(row)>0:
        v = row["throughput_ops"].values[0]
        ref2_map = {"workload_a":12000,"workload_b":18000,"workload_c":20000}
        ref2_v   = ref2_map[wl]
        pct      = (v/ref2_v)*100
        p(f"  {wl.upper()} high: {v:>8,.1f} ops/sec "
          f"vs REF-2 {ref2_v:>8,} ops/sec "
          f"= {pct:.1f}% dari performa REF-2")

p("""
INTERPRETASI vs REF-2:
- CockroachDB di Docker 3GB mencapai ~15-20% dari performa
  enterprise hardware REF-2 — wajar mengingat perbedaan resource
  40x lipat (3GB vs 122GB RAM)
- Pola workload konsisten: Workload C > B > A untuk throughput,
  sama dengan tren di REF-2
- Ini mengkonfirmasi bahwa CockroachDB memiliki karakteristik
  performa yang konsisten lintas environment, hanya magnitude
  yang berbeda sesuai resource yang tersedia""")

# ════════════════════════════════════════════════════════════
p("\n\n" + "=" * 70)
p("5F. IMPLIKASI PRAKTIS: KAPAN PAKAI MYSQL, COCKROACHDB, MONGODB?")
p("=" * 70)

# Hitung rata-rata throughput per database
for db in ["mysql","cockroachdb","mongodb"]:
    avg_all = df[(df["database"]==db)&(df["threads"]==4)]["throughput_ops"].mean()
    avg_read = df[(df["database"]==db)&(df["threads"]==4)&
                  (df["workload"].isin(["workload_b","workload_c","workload_d"]))
                  ]["throughput_ops"].mean()
    avg_write = df[(df["database"]==db)&(df["threads"]==4)&
                   (df["workload"].isin(["workload_a","workload_e","workload_f"]))
                   ]["throughput_ops"].mean()
    p(f"\n  {db.upper()}")
    p(f"  Avg throughput (semua workload) : {avg_all:>10,.1f} ops/sec")
    p(f"  Avg throughput (read-heavy)     : {avg_read:>10,.1f} ops/sec")
    p(f"  Avg throughput (write-heavy)    : {avg_write:>10,.1f} ops/sec")

p("""
REKOMENDASI PENGGUNAAN:

MySQL 8.0:
  ✓ Terbaik untuk workload read-heavy (B, C, D)
  ✓ Throughput tertinggi di hampir semua skenario
  ✓ Latency READ paling rendah dan konsisten
  ✓ Cocok untuk: aplikasi web, CMS, e-commerce, OLTP tradisional
  ✗ Kurang cocok untuk: distributed deployment, horizontal scaling

CockroachDB 23.2:
  ✓ Satu-satunya NewSQL dengan PostgreSQL-compatible interface
  ✓ Dirancang untuk distributed & fault-tolerant deployment
  ✓ Pola throughput konsisten lintas workload
  ✗ Throughput terendah di lingkungan single-node resource-constrained
  ✗ Latency UPDATE tertinggi di semua workload
  ✓ Cocok untuk: sistem yang butuh HA, geo-distributed, ACID compliance
  ✗ Kurang cocok untuk: single-node, resource-constrained environment

MongoDB 7.0:
  ✓ Performa kompetitif dengan MySQL di workload mixed
  ✓ Latency READ sangat rendah dan konsisten
  ✓ Fleksibilitas schema (schemaless)
  ✓ Cocok untuk: aplikasi dengan data tidak terstruktur,
    real-time analytics, content management
  ✗ Kurang cocok untuk: transaksi kompleks multi-document ACID""")

# ════════════════════════════════════════════════════════════
p("\n\n" + "=" * 70)
p("STATISTIK RINGKASAN KESELURUHAN")
p("=" * 70)

p("\nThroughput Tertinggi per Database (semua kombinasi):")
for db in ["mysql","cockroachdb","mongodb"]:
    max_row = df[df["database"]==db].loc[
        df[df["database"]==db]["throughput_ops"].idxmax()]
    p(f"  {db:<15}: {max_row['throughput_ops']:>10,.1f} ops/sec "
      f"({max_row['workload']}, {max_row['volume']}, "
      f"threads={int(max_row['threads'])})")

p("\nThroughput Rata-rata per Database (thread=4, high volume):")
high4 = df[(df["threads"]==4)&(df["volume"]=="high")]
for db in ["mysql","cockroachdb","mongodb"]:
    avg = high4[high4["database"]==db]["throughput_ops"].mean()
    p(f"  {db:<15}: {avg:>10,.1f} ops/sec")

p("\nP99 Latency READ Rata-rata (thread=4, high volume):")
for db in ["mysql","cockroachdb","mongodb"]:
    avg = high4[high4["database"]==db]["read_p99_latency_us"].mean()
    p(f"  {db:<15}: {avg:>10,.1f} µs")

# Simpan
result_text = "\n".join(output)
with open("/home/chari/db-benchmark/analysis/summary_fase5.txt","w") as f:
    f.write(result_text)
print(result_text)
print("\n✅ Summary tersimpan di: analysis/summary_fase5.txt")
