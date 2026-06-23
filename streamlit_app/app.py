import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
import os

st.set_page_config(
    page_title="DB Benchmark Dashboard",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Constants ────────────────────────────────────────────────────
DB_COLORS = {
    "mysql":       "#1f77b4",
    "cockroachdb": "#ff7f0e",
    "mongodb":     "#2ca02c"
}
DB_LABELS = {
    "mysql":       "MySQL 8.0",
    "cockroachdb": "CockroachDB 23.2",
    "mongodb":     "MongoDB 7.0"
}
WL_LABELS = {
    "workload_a": "A — 50R/50U",
    "workload_b": "B — 95R/5U",
    "workload_c": "C — 100R",
    "workload_d": "D — 95R/5I",
    "workload_e": "E — 95S/5I",
    "workload_f": "F — 50R/50RMW"
}
WL_DESC = {
    "workload_a": "Session Store — 50% Read, 50% Update",
    "workload_b": "Photo Tagging — 95% Read, 5% Update",
    "workload_c": "User Profile Cache — 100% Read",
    "workload_d": "User Status Feed — 95% Read, 5% Insert",
    "workload_e": "Threaded Conversation — 95% Scan, 5% Insert",
    "workload_f": "Read-Modify-Write — 50% Read, 50% RMW"
}

# ── CSS ──────────────────────────────────────────────────────────
st.markdown("""
<style>
    [data-testid="stMetricValue"] { font-size: 1.4rem; }
    .section-title {
        font-size: 1.1rem; font-weight: 600;
        color: #1f2937; margin-bottom: 4px;
    }
</style>
""", unsafe_allow_html=True)

# ── Data Loading ─────────────────────────────────────────────────
@st.cache_data
def load_data():
    candidates = [
        "../analysis/data/results_raw.csv",
        "analysis/data/results_raw.csv",
        os.path.expanduser("~/db-benchmark/analysis/data/results_raw.csv"),
    ]
    for p in candidates:
        if os.path.exists(p):
            return pd.read_csv(p)
    return None

df = load_data()

# ── Header ───────────────────────────────────────────────────────
st.title("🗄️ Database Performance Benchmark")
st.markdown(
    "**MySQL 8.0** (RDBMS) · **CockroachDB 23.2** (NewSQL) · **MongoDB 7.0** (NoSQL) · "
    "YCSB 0.17.0 · Docker WSL2 · 144 experimental runs"
)
st.divider()

if df is None:
    st.error("❌ results_raw.csv tidak ditemukan.")
    st.code("Jalankan dari: cd ~/db-benchmark/streamlit_app && streamlit run app.py")
    st.stop()

# ── Sidebar ──────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Filter")

    sel_vol = st.selectbox(
        "Data Volume",
        ["low","high"],
        format_func=lambda x: f"{'Low' if x=='low' else 'High'} Volume ({'100K' if x=='low' else '1M'} records)"
    )
    sel_thr = st.selectbox("Thread Count", [1,4,8,16], index=1)
    sel_wls = st.multiselect(
        "Workloads",
        list(WL_LABELS.keys()),
        default=list(WL_LABELS.keys()),
        format_func=lambda x: WL_LABELS[x]
    )
    sel_dbs = st.multiselect(
        "Databases",
        ["mysql","cockroachdb","mongodb"],
        default=["mysql","cockroachdb","mongodb"],
        format_func=lambda x: DB_LABELS[x]
    )

    st.divider()
    st.markdown("**Experiment Info**")
    st.markdown("- 3 databases × 6 workloads")
    st.markdown("- 2 volumes × 4 threads")
    st.markdown("- **Total: 144 runs**")
    st.markdown("- Host: Ryzen 5 6600H, 16 GB")
    st.markdown("- Per DB: 3 GB RAM, 2 vCPU")

# ── Filtered subset ──────────────────────────────────────────────
dff = df[
    (df["volume"]   == sel_vol) &
    (df["threads"]  == sel_thr) &
    (df["workload"].isin(sel_wls)) &
    (df["database"].isin(sel_dbs))
].copy()

# ── Summary Metrics ──────────────────────────────────────────────
m_cols = st.columns(4)
db_order = ["mysql","cockroachdb","mongodb"]
for i, db in enumerate([d for d in db_order if d in sel_dbs][:3]):
    sub = dff[dff["database"]==db]
    with m_cols[i]:
        st.metric(
            DB_LABELS[db],
            f"{sub['throughput_ops'].mean():,.0f} ops/s" if len(sub)>0 else "N/A",
            delta=f"Peak {sub['throughput_ops'].max():,.0f}" if len(sub)>0 else None,
            help="Average throughput across selected workloads"
        )

if len(dff) > 0 and len(sel_dbs) > 0:
    winner_db = dff.groupby("database")["throughput_ops"].mean().idxmax()
    with m_cols[3]:
        st.metric(
            "🏆 Winner",
            DB_LABELS.get(winner_db,"—"),
            delta="by throughput average"
        )

# ── Tabs ─────────────────────────────────────────────────────────
tabs = st.tabs([
    "📈 Throughput",
    "⏱️ Latency",
    "🧵 Thread Scaling",
    "📦 Low vs High Volume",
    "🔥 Heatmap",
    "🔬 Comparison vs Pandey (2020)",
    "📋 Raw Data"
])

WL_ORDER = ["workload_a","workload_b","workload_c","workload_d","workload_e","workload_f"]

# ── TAB 1: Throughput ────────────────────────────────────────────
with tabs[0]:
    st.markdown(f"<p class='section-title'>Throughput per Workload — {sel_vol.capitalize()} Volume, {sel_thr} Thread(s)</p>", unsafe_allow_html=True)

    wl_x = [w for w in WL_ORDER if w in sel_wls]
    fig = go.Figure()
    for db in sel_dbs:
        sub = dff[dff["database"]==db]
        y   = [sub[sub["workload"]==w]["throughput_ops"].values[0]
               if len(sub[sub["workload"]==w])>0 else 0 for w in wl_x]
        fig.add_trace(go.Bar(
            name=DB_LABELS[db], x=[WL_LABELS[w] for w in wl_x], y=y,
            marker_color=DB_COLORS[db],
            text=[f"{v:,.0f}" for v in y], textposition="outside", textfont_size=10
        ))
    fig.update_layout(
        barmode="group", height=480,
        xaxis_title="Workload", yaxis_title="Throughput (ops/sec)",
        plot_bgcolor="white", yaxis_gridcolor="#f0f0f0",
        legend=dict(orientation="h", y=1.08),
        margin=dict(t=20,b=60)
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("**Workload Descriptions**")
    c1,c2,c3 = st.columns(3)
    for i,wl in enumerate(wl_x):
        [c1,c2,c3][i%3].info(f"**{WL_LABELS[wl]}**\n\n{WL_DESC[wl]}")

# ── TAB 2: Latency ───────────────────────────────────────────────
with tabs[1]:
    st.markdown("<p class='section-title'>READ Latency Analysis</p>", unsafe_allow_html=True)

    lat_wls = [w for w in WL_ORDER if w in sel_wls and w != "workload_e"]
    metric  = st.radio(
        "Latency Metric",
        ["read_avg_latency_us","read_p95_latency_us","read_p99_latency_us"],
        format_func=lambda x: {"read_avg_latency_us":"Average (µs)",
                                "read_p95_latency_us":"P95 (µs)",
                                "read_p99_latency_us":"P99 (µs)"}[x],
        horizontal=True
    )

    fig2 = go.Figure()
    for db in sel_dbs:
        sub = dff[dff["database"]==db]
        y   = []
        for wl in lat_wls:
            r = sub[sub["workload"]==wl]
            v = r[metric].values[0] if len(r)>0 and not pd.isna(r[metric].values[0]) else 0
            y.append(v)
        fig2.add_trace(go.Bar(
            name=DB_LABELS[db], x=[WL_LABELS[w] for w in lat_wls], y=y,
            marker_color=DB_COLORS[db],
            text=[f"{v:,.0f}" for v in y], textposition="outside", textfont_size=10
        ))
    fig2.update_layout(
        barmode="group", height=420,
        xaxis_title="Workload", yaxis_title="Latency (µs) — Lower is Better",
        plot_bgcolor="white", yaxis_gridcolor="#f0f0f0",
        legend=dict(orientation="h", y=1.08),
    )
    st.plotly_chart(fig2, use_container_width=True)

    # Latency table
    rows = []
    for wl in lat_wls:
        for db in sel_dbs:
            r = dff[(dff["database"]==db)&(dff["workload"]==wl)]
            if len(r) > 0:
                rows.append({
                    "Workload": WL_LABELS[wl],
                    "Database": DB_LABELS[db],
                    "Throughput": f"{r['throughput_ops'].values[0]:,.0f}",
                    "Avg (µs)": f"{r['read_avg_latency_us'].values[0]:,.1f}" if not pd.isna(r['read_avg_latency_us'].values[0]) else "—",
                    "P95 (µs)": f"{r['read_p95_latency_us'].values[0]:,.0f}" if not pd.isna(r['read_p95_latency_us'].values[0]) else "—",
                    "P99 (µs)": f"{r['read_p99_latency_us'].values[0]:,.0f}" if not pd.isna(r['read_p99_latency_us'].values[0]) else "—",
                })
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    st.caption("⚠️ Workload E has no READ operation — excluded from latency analysis.")

# ── TAB 3: Thread Scaling ────────────────────────────────────────
with tabs[2]:
    st.markdown("<p class='section-title'>Throughput vs Thread Count</p>", unsafe_allow_html=True)

    wl_t = st.selectbox(
        "Workload",
        [w for w in WL_ORDER if w in sel_wls],
        format_func=lambda x: WL_LABELS[x]
    )
    vol_t = st.radio("Volume", ["low","high"],
                     format_func=lambda x: f"{'Low (100K)' if x=='low' else 'High (1M)'}",
                     horizontal=True)

    td = df[(df["volume"]==vol_t)&(df["workload"]==wl_t)&(df["database"].isin(sel_dbs))].sort_values("threads")

    fig3 = go.Figure()
    for db in sel_dbs:
        s = td[td["database"]==db].sort_values("threads")
        if len(s) == 0: continue
        fig3.add_trace(go.Scatter(
            x=s["threads"], y=s["throughput_ops"],
            mode="lines+markers+text",
            name=DB_LABELS[db],
            line=dict(color=DB_COLORS[db], width=2.5),
            marker=dict(size=10),
            text=[f"{v:,.0f}" for v in s["throughput_ops"]],
            textposition="top center", textfont_size=10
        ))
    fig3.update_layout(
        xaxis=dict(title="Threads", tickvals=[1,4,8,16]),
        yaxis=dict(title="Throughput (ops/sec)", gridcolor="#f0f0f0"),
        plot_bgcolor="white", height=420,
        legend=dict(orientation="h", y=1.08),
    )
    st.plotly_chart(fig3, use_container_width=True)

    # Scale table
    scale_rows = []
    for db in sel_dbs:
        s = td[td["database"]==db].sort_values("threads")
        t1  = s[s["threads"]==1]["throughput_ops"].values
        t4  = s[s["threads"]==4]["throughput_ops"].values
        t8  = s[s["threads"]==8]["throughput_ops"].values
        t16 = s[s["threads"]==16]["throughput_ops"].values
        scale_rows.append({
            "Database": DB_LABELS[db],
            "T=1":  f"{t1[0]:,.0f}"  if len(t1)>0  else "—",
            "T=4":  f"{t4[0]:,.0f}"  if len(t4)>0  else "—",
            "T=8":  f"{t8[0]:,.0f}"  if len(t8)>0  else "—",
            "T=16": f"{t16[0]:,.0f}" if len(t16)>0 else "—",
            "Scale (1→16)": f"{t16[0]/t1[0]:.2f}×" if len(t1)>0 and len(t16)>0 and t1[0]>0 else "—"
        })
    if scale_rows:
        st.dataframe(pd.DataFrame(scale_rows), use_container_width=True, hide_index=True)

# ── TAB 4: Low vs High Volume ────────────────────────────────────
with tabs[3]:
    st.markdown("<p class='section-title'>Low (100K) vs High (1M) Volume Comparison</p>", unsafe_allow_html=True)

    wl_x2 = [w for w in WL_ORDER if w in sel_wls]
    cols_db = st.columns(len(sel_dbs)) if sel_dbs else [st]

    for ci, db in enumerate(sel_dbs):
        lo = df[(df["database"]==db)&(df["volume"]=="low")&(df["threads"]==sel_thr)&(df["workload"].isin(wl_x2))]
        hi = df[(df["database"]==db)&(df["volume"]=="high")&(df["threads"]==sel_thr)&(df["workload"].isin(wl_x2))]
        with cols_db[ci]:
            st.markdown(f"**{DB_LABELS[db]}**")
            fig4 = go.Figure()
            fig4.add_trace(go.Bar(
                name="Low (100K)",
                x=[WL_LABELS[w] for w in wl_x2],
                y=[lo[lo["workload"]==w]["throughput_ops"].values[0] if len(lo[lo["workload"]==w])>0 else 0 for w in wl_x2],
                marker_color="#4c9be8"
            ))
            fig4.add_trace(go.Bar(
                name="High (1M)",
                x=[WL_LABELS[w] for w in wl_x2],
                y=[hi[hi["workload"]==w]["throughput_ops"].values[0] if len(hi[hi["workload"]==w])>0 else 0 for w in wl_x2],
                marker_color="#e8834c"
            ))
            fig4.update_layout(
                barmode="group", height=320,
                plot_bgcolor="white", yaxis_gridcolor="#f0f0f0",
                legend=dict(orientation="h", y=1.15),
                margin=dict(t=10,b=60,l=40,r=10),
                font_size=10
            )
            st.plotly_chart(fig4, use_container_width=True)

    # Change table
    chg = []
    for db in sel_dbs:
        for wl in wl_x2:
            lo_v = df[(df["database"]==db)&(df["volume"]=="low")&(df["threads"]==sel_thr)&(df["workload"]==wl)]["throughput_ops"].values
            hi_v = df[(df["database"]==db)&(df["volume"]=="high")&(df["threads"]==sel_thr)&(df["workload"]==wl)]["throughput_ops"].values
            if len(lo_v)>0 and len(hi_v)>0 and lo_v[0]>0:
                pct = (hi_v[0]-lo_v[0])/lo_v[0]*100
                chg.append({
                    "Database": DB_LABELS[db],
                    "Workload": WL_LABELS[wl],
                    "Low (ops/s)": f"{lo_v[0]:,.0f}",
                    "High (ops/s)": f"{hi_v[0]:,.0f}",
                    "Change (%)": f"{'+' if pct>=0 else ''}{pct:.1f}%",
                    "": "📈" if pct>=0 else "📉"
                })
    if chg:
        st.dataframe(pd.DataFrame(chg), use_container_width=True, hide_index=True)

# ── TAB 5: Heatmap ───────────────────────────────────────────────
with tabs[4]:
    col_h1, col_h2 = st.columns(2)

    with col_h1:
        st.markdown("<p class='section-title'>Throughput Heatmap</p>", unsafe_allow_html=True)
        if len(dff) > 0:
            piv = dff.pivot_table(index="database", columns="workload",
                                  values="throughput_ops", aggfunc="mean")
            piv.index   = [DB_LABELS.get(d,d) for d in piv.index]
            piv.columns = [WL_LABELS.get(w,w) for w in piv.columns]
            fig5 = px.imshow(piv, text_auto=".0f",
                             color_continuous_scale="YlOrRd", aspect="auto",
                             labels=dict(color="ops/s"))
            fig5.update_layout(height=280, margin=dict(t=10,b=10))
            st.plotly_chart(fig5, use_container_width=True)
            st.caption("Higher = better throughput")

    with col_h2:
        st.markdown("<p class='section-title'>P99 READ Latency Heatmap</p>", unsafe_allow_html=True)
        lat_df = dff[dff["workload"] != "workload_e"]
        if len(lat_df) > 0:
            piv2 = lat_df.pivot_table(index="database", columns="workload",
                                      values="read_p99_latency_us", aggfunc="mean")
            piv2.index   = [DB_LABELS.get(d,d) for d in piv2.index]
            piv2.columns = [WL_LABELS.get(w,w) for w in piv2.columns]
            fig5b = px.imshow(piv2, text_auto=".0f",
                              color_continuous_scale="Blues_r", aspect="auto",
                              labels=dict(color="P99 (µs)"))
            fig5b.update_layout(height=280, margin=dict(t=10,b=10))
            st.plotly_chart(fig5b, use_container_width=True)
            st.caption("Lower = better tail latency. WL-E excluded (no READ).")

# ── TAB 6: Comparison vs Pandey ──────────────────────────────────
with tabs[5]:
    st.markdown("<p class='section-title'>Methodological Comparison: This Study vs Pandey (2020)</p>", unsafe_allow_html=True)

    method_df = pd.DataFrame({
        "Parameter": [
            "MySQL Version","MongoDB Version","NewSQL Database",
            "YCSB Version","Workloads Tested","Max Ops Count",
            "Thread Configuration","Latency Metrics",
            "DB Config Documented","Platform","Reproducibility","Paradigms Covered"
        ],
        "Pandey (2020)": [
            "5.7.31","4.4.0","Not included",
            "0.17.0","A, C, F (3 of 6)","200,000",
            "Inconsistent (32T for A, 1T for C)","Average only",
            "Version string only","AWS EC2 t2.large","❌ Instance expired","RDBMS + NoSQL"
        ],
        "This Study": [
            "8.0","7.0","CockroachDB 23.2",
            "0.17.0","A, B, C, D, E, F (all 6)","1,000,000",
            "Uniform: 1, 4, 8, 16 threads","Avg + P95 + P99",
            "Full parameters documented","Docker 3GB/2vCPU isolated","✅ Docker Compose","RDBMS + NewSQL + NoSQL"
        ]
    })
    st.dataframe(method_df, use_container_width=True, hide_index=True)

    st.divider()
    st.markdown("<p class='section-title'>Winner Determination: This Study vs Pandey (2020)</p>", unsafe_allow_html=True)

    winner_df = pd.DataFrame({
        "Workload": ["A","A","A","C","C","F","F","F"],
        "Volume":   ["Low","Low","High","Low","High","Low","Low","High"],
        "Thread":   ["4T","8T","4T","1T","4T","4T","8T","4T"],
        "Pandey Winner":      ["MongoDB","MongoDB","MongoDB","MongoDB","MongoDB","MongoDB","MongoDB","MongoDB"],
        "This Study Winner":  ["MongoDB","MongoDB","MySQL","MySQL","MySQL","MongoDB","MySQL","MySQL"],
        "Consistent?":        ["✅ Yes","✅ Yes","❌ No","❌ No","❌ No","✅ Yes","❌ No","❌ No"],
        "Explanation": [
            "Both agree","Both agree",
            "Buffer pool warm-up + MySQL 8.0 optimizer",
            "MySQL 8.0 optimizer superiority",
            "InnoDB buffer pool saturation benefit",
            "Both agree",
            "MySQL multi-thread RMW scaling",
            "Buffer pool + MySQL 8.0 RMW optimization"
        ]
    })

    def highlight_consistent(row):
        if row["Consistent?"] == "✅ Yes":
            return ["background-color: #d4edda"]*len(row)
        elif row["Consistent?"] == "❌ No":
            return ["background-color: #f8d7da"]*len(row)
        return [""]*len(row)

    st.dataframe(
        winner_df.style.apply(highlight_consistent, axis=1),
        use_container_width=True, hide_index=True
    )
    st.caption("🟢 Green = consistent with Pandey (2020)  🔴 Red = reversed — MySQL wins in this study")

    # Summary
    st.divider()
    c1,c2,c3 = st.columns(3)
    c1.metric("Consistent configurations", "3 of 8", delta="37.5%")
    c2.metric("Reversed configurations",   "5 of 8", delta="-62.5%")
    c3.metric("Main cause", "MySQL 5.7→8.0 + InnoDB config")

# ── TAB 7: Raw Data ──────────────────────────────────────────────
with tabs[6]:
    st.markdown("<p class='section-title'>Raw Benchmark Data (144 Runs)</p>", unsafe_allow_html=True)

    c1,c2,c3 = st.columns(3)
    fv = c1.multiselect("Volume",   ["low","high"],    default=["low","high"],  key="rv")
    ft = c2.multiselect("Threads",  [1,4,8,16],        default=[1,4,8,16],      key="rt")
    fd = c3.multiselect("Database", list(DB_LABELS.keys()), default=list(DB_LABELS.keys()),
                        format_func=lambda x: DB_LABELS[x], key="rd")

    raw = df[(df["volume"].isin(fv))&(df["threads"].isin(ft))&(df["database"].isin(fd))].copy()
    raw["database"] = raw["database"].map(DB_LABELS)
    raw["workload"]  = raw["workload"].map(WL_LABELS)

    cols_show = ["database","workload","volume","threads",
                 "throughput_ops","read_avg_latency_us","read_p95_latency_us","read_p99_latency_us"]
    cols_avail = [c for c in cols_show if c in raw.columns]
    rename = {
        "database":"Database","workload":"Workload","volume":"Volume","threads":"Threads",
        "throughput_ops":"Throughput (ops/s)","read_avg_latency_us":"READ Avg (µs)",
        "read_p95_latency_us":"READ P95 (µs)","read_p99_latency_us":"READ P99 (µs)"
    }
    display_raw = raw[cols_avail].rename(columns=rename)

    st.dataframe(display_raw, use_container_width=True, hide_index=True)
    st.caption(f"Showing {len(display_raw)} of {len(df)} total records")

    st.download_button(
        "⬇️ Download Filtered CSV",
        display_raw.to_csv(index=False).encode("utf-8"),
        file_name="benchmark_filtered.csv",
        mime="text/csv"
    )

# ── Footer ───────────────────────────────────────────────────────
st.divider()
st.markdown(
    "<div style='text-align:center;color:#888;font-size:12px;'>"
    "DB Benchmark Research · YCSB 0.17.0 · Docker WSL2 · "
    "MySQL 8.0 · CockroachDB 23.2 · MongoDB 7.0"
    "</div>",
    unsafe_allow_html=True
)
