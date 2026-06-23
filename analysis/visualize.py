import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import numpy as np
import os

# ── Setup ────────────────────────────────────────────────────
df = pd.read_csv("/home/chari/db-benchmark/analysis/data/results_raw.csv")
CHART_DIR = "/home/chari/db-benchmark/analysis/charts"
os.makedirs(CHART_DIR, exist_ok=True)

# Warna konsisten per database
DB_COLORS = {
    "mysql"       : "#1f77b4",
    "cockroachdb" : "#ff7f0e",
    "mongodb"     : "#2ca02c"
}
DB_LABELS = {
    "mysql"       : "MySQL 8.0",
    "cockroachdb" : "CockroachDB 23.2",
    "mongodb"     : "MongoDB 7.0"
}
WORKLOAD_LABELS = {
    "workload_a": "A\n(50R/50U)",
    "workload_b": "B\n(95R/5U)",
    "workload_c": "C\n(100R)",
    "workload_d": "D\n(95R/5I)",
    "workload_e": "E\n(95S/5I)",
    "workload_f": "F\n(50R/50RMW)"
}
DATABASES  = ["mysql", "cockroachdb", "mongodb"]
WORKLOADS  = ["workload_a","workload_b","workload_c",
              "workload_d","workload_e","workload_f"]
VOLUMES    = ["low", "high"]
THREADS    = [1, 4, 8, 16]

sns.set_theme(style="whitegrid", font_scale=1.1)

def save_fig(fig, filename):
    path = os.path.join(CHART_DIR, filename)
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Tersimpan: {path}")

# ════════════════════════════════════════════════════════════
# GRAFIK 1 — Throughput per Workload (grouped bar)
# Satu grafik per volume (low & high), thread=4 sebagai representatif
# ════════════════════════════════════════════════════════════
for volume in VOLUMES:
    subset = df[(df["volume"] == volume) & (df["threads"] == 4)]

    fig, ax = plt.subplots(figsize=(12, 6))
    x      = np.arange(len(WORKLOADS))
    width  = 0.25

    for i, db in enumerate(DATABASES):
        vals = []
        for wl in WORKLOADS:
            row = subset[(subset["database"] == db) & (subset["workload"] == wl)]
            vals.append(row["throughput_ops"].values[0] if len(row) > 0 else 0)
        bars = ax.bar(x + i*width, vals, width,
                      label=DB_LABELS[db],
                      color=DB_COLORS[db],
                      edgecolor="white", linewidth=0.5)
        for bar, val in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width()/2,
                    bar.get_height() + 20,
                    f"{val:.0f}", ha="center", va="bottom",
                    fontsize=7, rotation=45)

    ax.set_xlabel("Workload", fontsize=12)
    ax.set_ylabel("Throughput (ops/sec)", fontsize=12)
    ax.set_title(
        f"Throughput per Workload — {volume.capitalize()} Volume "
        f"({'100K' if volume=='low' else '1M'} records, 4 threads)",
        fontsize=13, fontweight="bold"
    )
    ax.set_xticks(x + width)
    ax.set_xticklabels([WORKLOAD_LABELS[w] for w in WORKLOADS])
    ax.legend(loc="upper right")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda x, _: f"{x:,.0f}"))
    save_fig(fig, f"01_throughput_per_workload_{volume}.png")

# ════════════════════════════════════════════════════════════
# GRAFIK 2 — Throughput vs Jumlah Thread (line chart)
# Per workload, per volume
# ════════════════════════════════════════════════════════════
for volume in VOLUMES:
    for wl in WORKLOADS:
        subset = df[(df["volume"] == volume) & (df["workload"] == wl)]

        fig, ax = plt.subplots(figsize=(8, 5))
        for db in DATABASES:
            data = subset[subset["database"] == db].sort_values("threads")
            ax.plot(data["threads"], data["throughput_ops"],
                    marker="o", linewidth=2,
                    label=DB_LABELS[db], color=DB_COLORS[db])
            for _, row in data.iterrows():
                ax.annotate(f"{row['throughput_ops']:.0f}",
                            (row["threads"], row["throughput_ops"]),
                            textcoords="offset points",
                            xytext=(0, 8), ha="center", fontsize=8)

        ax.set_xlabel("Jumlah Thread", fontsize=12)
        ax.set_ylabel("Throughput (ops/sec)", fontsize=12)
        ax.set_title(
            f"Throughput vs Thread — Workload {wl[-1].upper()} "
            f"({volume.capitalize()} Volume, "
            f"{'100K' if volume=='low' else '1M'} records)",
            fontsize=12, fontweight="bold"
        )
        ax.set_xticks(THREADS)
        ax.legend()
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(
            lambda x, _: f"{x:,.0f}"))
        save_fig(fig,
            f"02_throughput_vs_thread_{wl}_{volume}.png")

# ════════════════════════════════════════════════════════════
# GRAFIK 3 — Latency Comparison (avg, P95, P99)
# Per volume, thread=4, operasi READ
# ════════════════════════════════════════════════════════════
for volume in VOLUMES:
    subset = df[(df["volume"] == volume) & (df["threads"] == 4)]

    fig, axes = plt.subplots(1, 3, figsize=(16, 6), sharey=False)
    metrics = [
        ("read_avg_latency_us", "Avg Latency"),
        ("read_p95_latency_us", "P95 Latency"),
        ("read_p99_latency_us", "P99 Latency")
    ]

    for ax, (col, title) in zip(axes, metrics):
        x     = np.arange(len(WORKLOADS))
        width = 0.25
        for i, db in enumerate(DATABASES):
            vals = []
            for wl in WORKLOADS:
                row = subset[
                    (subset["database"] == db) &
                    (subset["workload"]  == wl)
                ]
                val = row[col].values[0] \
                      if len(row) > 0 and not pd.isna(row[col].values[0]) \
                      else 0
                vals.append(val)
            ax.bar(x + i*width, vals, width,
                   label=DB_LABELS[db],
                   color=DB_COLORS[db],
                   edgecolor="white", linewidth=0.5)

        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("Workload")
        ax.set_ylabel("Latency (µs)")
        ax.set_xticks(x + width)
        ax.set_xticklabels([WORKLOAD_LABELS[w] for w in WORKLOADS],
                           fontsize=8)
        ax.legend(fontsize=7)
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(
            lambda x, _: f"{x:,.0f}"))

    fig.suptitle(
        f"READ Latency per Workload — {volume.capitalize()} Volume "
        f"({'100K' if volume=='low' else '1M'} records, 4 threads)",
        fontsize=13, fontweight="bold", y=1.02
    )
    save_fig(fig, f"03_read_latency_comparison_{volume}.png")

# ════════════════════════════════════════════════════════════
# GRAFIK 4 — Low vs High Volume Comparison
# Throughput, thread=4, semua workload
# ════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 3, figsize=(18, 6), sharey=False)

for ax, db in zip(axes, DATABASES):
    x     = np.arange(len(WORKLOADS))
    width = 0.35
    for j, volume in enumerate(VOLUMES):
        subset = df[(df["database"] == db) &
                    (df["volume"]   == volume) &
                    (df["threads"]  == 4)]
        vals = []
        for wl in WORKLOADS:
            row = subset[subset["workload"] == wl]
            vals.append(row["throughput_ops"].values[0]
                        if len(row) > 0 else 0)
        color = "#4c9be8" if volume == "low" else "#e8834c"
        label = "Low (100K)" if volume == "low" else "High (1M)"
        bars = ax.bar(x + j*width, vals, width,
                      label=label, color=color,
                      edgecolor="white", linewidth=0.5)

    ax.set_title(DB_LABELS[db], fontsize=11, fontweight="bold")
    ax.set_xlabel("Workload")
    ax.set_ylabel("Throughput (ops/sec)")
    ax.set_xticks(x + width/2)
    ax.set_xticklabels([WORKLOAD_LABELS[w] for w in WORKLOADS],
                       fontsize=8)
    ax.legend()
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(
        lambda x, _: f"{x:,.0f}"))

fig.suptitle(
    "Perbandingan Low vs High Volume — Throughput (4 threads)",
    fontsize=13, fontweight="bold"
)
save_fig(fig, "04_low_vs_high_volume_throughput.png")

# ════════════════════════════════════════════════════════════
# GRAFIK 5 — Heatmap Throughput (semua kombinasi)
# ════════════════════════════════════════════════════════════
for volume in VOLUMES:
    subset = df[(df["volume"] == volume) & (df["threads"] == 4)]
    pivot  = subset.pivot_table(
        index="database", columns="workload",
        values="throughput_ops", aggfunc="mean"
    )
    pivot.index   = [DB_LABELS[d] for d in pivot.index]
    pivot.columns = [WORKLOAD_LABELS[w].replace("\n", " ")
                     for w in pivot.columns]

    fig, ax = plt.subplots(figsize=(10, 4))
    sns.heatmap(pivot, annot=True, fmt=".0f",
                cmap="YlOrRd", linewidths=0.5,
                linecolor="white", ax=ax,
                cbar_kws={"label": "Throughput (ops/sec)"})
    ax.set_title(
        f"Heatmap Throughput — {volume.capitalize()} Volume "
        f"({'100K' if volume=='low' else '1M'} records, 4 threads)",
        fontsize=13, fontweight="bold"
    )
    ax.set_xlabel("Workload")
    ax.set_ylabel("")
    save_fig(fig, f"05_heatmap_throughput_{volume}.png")

# ════════════════════════════════════════════════════════════
# GRAFIK 6 — UPDATE Latency Comparison (workload A & F)
# ════════════════════════════════════════════════════════════
for volume in VOLUMES:
    subset = df[(df["volume"] == volume) & (df["threads"] == 4) &
                (df["workload"].isin(["workload_a", "workload_f"]))]

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    for ax, wl in zip(axes, ["workload_a", "workload_f"]):
        data = subset[subset["workload"] == wl]
        x    = np.arange(3)
        metrics_map = {
            "Avg"  : "update_avg_latency_us",
            "P95"  : "update_p95_latency_us",
            "P99"  : "update_p99_latency_us"
        }
        width = 0.25
        for i, db in enumerate(DATABASES):
            row  = data[data["database"] == db]
            vals = [
                row[col].values[0]
                if len(row) > 0 and not pd.isna(row[col].values[0])
                else 0
                for col in metrics_map.values()
            ]
            ax.bar(x + i*width, vals, width,
                   label=DB_LABELS[db],
                   color=DB_COLORS[db],
                   edgecolor="white")
        ax.set_title(
            f"UPDATE Latency — Workload {wl[-1].upper()}",
            fontweight="bold"
        )
        ax.set_xticks(x + width)
        ax.set_xticklabels(list(metrics_map.keys()))
        ax.set_ylabel("Latency (µs)")
        ax.legend(fontsize=8)
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(
            lambda x, _: f"{x:,.0f}"))

    fig.suptitle(
        f"UPDATE Latency — {volume.capitalize()} Volume "
        f"({'100K' if volume=='low' else '1M'} records, 4 threads)",
        fontsize=13, fontweight="bold"
    )
    save_fig(fig, f"06_update_latency_{volume}.png")

print("\n✅ Semua grafik selesai dibuat!")
print(f"Lokasi: {CHART_DIR}")
print(f"Total grafik: cek dengan -> ls {CHART_DIR} | wc -l")
