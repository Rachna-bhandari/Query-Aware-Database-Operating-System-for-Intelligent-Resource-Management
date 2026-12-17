import altair as alt
import pandas as pd
import streamlit as st

from compare import run_comparison
from queries import SAMPLE_QUERIES

st.set_page_config(page_title="Query-Aware Database OS", page_icon="🗄️", layout="wide")

# ---------- colours and labels (used everywhere, so they stay consistent) ----------
LEVEL_COLORS = {"LIGHT": "#16a34a", "MEDIUM": "#d97706", "HEAVY": "#dc2626"}
LEVEL_LABELS = {"LIGHT": "🟢 LIGHT", "MEDIUM": "🟠 MEDIUM", "HEAVY": "🔴 HEAVY"}
SCHEDULERS = ["FCFS", "Query-Aware"]
SCHEDULER_COLORS = ["#94a3b8", "#1d4ed8"]

# ---------- a little CSS for a cleaner look ----------
st.markdown("""
<style>
.block-container {padding-top: 2rem; max-width: 1300px;}
div[data-testid="stMetric"] {
    background: white; border: 1px solid #d5dde8; border-radius: 8px; padding: 14px 18px;
}
.subtitle {color: #475569; margin-top: -0.6rem; margin-bottom: 1.2rem;}
</style>
""", unsafe_allow_html=True)


# ---------- helper functions ----------
def percent_better(old, new):
    if old == 0:
        return 0
    return (old - new) / old * 100


def to_table(timeline, scheduler_name):
    df = pd.DataFrame(timeline)
    df["scheduler"] = scheduler_name
    df["level_label"] = df["level"].map(LEVEL_LABELS)
    return df


def bigger_chart_text(chart):
    """Make axis, legend and facet labels easier to read."""
    return (chart
            .configure_axis(labelFontSize=14, titleFontSize=15)
            .configure_legend(labelFontSize=14, titleFontSize=15)
            .configure_header(labelFontSize=15))


def timeline_chart(fcfs_df, smart_df):
    """Gantt chart: one bar per query, FCFS on top, Query-Aware below."""
    df = pd.concat([fcfs_df, smart_df])
    df = df[["scheduler", "id", "level", "start", "end", "waiting", "sql"]].copy()
    df["middle"] = (df["start"] + df["end"]) / 2
    for column in ["start", "end", "waiting"]:
        df[column] = df[column].round(2)

    bars = alt.Chart(df).mark_bar(height=44, stroke="white", strokeWidth=1).encode(
        x=alt.X("start:Q", title="Time (ms)"),
        x2="end:Q",
        y=alt.Y("scheduler:N", title=None, sort=SCHEDULERS),
        color=alt.Color("level:N", title="Query level",
                        scale=alt.Scale(domain=list(LEVEL_COLORS), range=list(LEVEL_COLORS.values()))),
        tooltip=[alt.Tooltip("id:N", title="Query #"), "level", "start", "end",
                 alt.Tooltip("waiting:Q", title="waited (ms)"), "sql"],
    ).interactive()

    numbers = alt.Chart(df).mark_text(color="white", fontSize=14).encode(
        x="middle:Q", y=alt.Y("scheduler:N", sort=SCHEDULERS), text="id:N")

    chart = (bars + numbers).properties(height=200)
    return bigger_chart_text(chart)


def metric_charts(fcfs_sum, smart_sum):
    """Four small bar charts, one per metric."""
    names = {"total_time": "Total time (ms)", "avg_waiting": "Avg waiting (ms)",
             "avg_turnaround": "Avg turnaround (ms)", "avg_memory": "Avg memory (MB)"}
    rows = []
    for key, label in names.items():
        rows.append({"metric": label, "scheduler": "FCFS", "value": round(fcfs_sum[key], 2)})
        rows.append({"metric": label, "scheduler": "Query-Aware", "value": round(smart_sum[key], 2)})

    chart = alt.Chart(pd.DataFrame(rows)).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
        x=alt.X("scheduler:N", title=None, sort=SCHEDULERS, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("value:Q", title=None),
        color=alt.Color("scheduler:N", legend=None,
                        scale=alt.Scale(domain=SCHEDULERS, range=SCHEDULER_COLORS)),
        tooltip=["metric", "scheduler", "value"],
    ).properties(width=150, height=240).facet(column=alt.Column("metric:N", title=None))
    return bigger_chart_text(chart.resolve_scale(y="independent"))


def show_query_table(df, hide_scheduler_columns=False):
    columns = ["id", "level_label", "rows", "access_type", "key", "exec_time",
               "start", "waiting", "memory_allocated", "sql"]
    st.dataframe(
        df[columns],
        hide_index=True,
        width="stretch",
        column_config={
            "id": st.column_config.NumberColumn("#", width="small"),
            "level_label": st.column_config.TextColumn("Level", width="small"),
            "rows": st.column_config.ProgressColumn(
                "Estimated rows", format="%d", min_value=0, max_value=int(max(df["rows"].max(), 1))),
            "access_type": st.column_config.TextColumn("Access", help="ALL = full table scan"),
            "key": st.column_config.TextColumn("Index used"),
            "exec_time": st.column_config.NumberColumn("Run time", format="%.2f ms"),
            "start": st.column_config.NumberColumn("Starts at", format="%.1f ms"),
            "waiting": st.column_config.NumberColumn("Waited", format="%.1f ms"),
            "memory_allocated": st.column_config.NumberColumn("Memory", format="%d MB"),
            "sql": st.column_config.TextColumn("SQL query", width="large"),
        },
    )


# ---------- sidebar: settings ----------
with st.sidebar:
    st.header("Scheduler settings")
    st.caption("Change these, then run the simulation again.")

    light_limit = st.slider("LIGHT: below this many rows", 100, 5000, 1000, step=100)
    heavy_limit = st.slider("HEAVY: at or above this many rows", 5000, 100000, 30000, step=5000)
    fcfs_memory = st.slider("FCFS memory per query (MB)", 10, 200, 100, step=10)

    st.divider()
    st.caption("Query-aware memory: LIGHT 10 MB, MEDIUM 50 MB, HEAVY 150 MB")


# ---------- header ----------
st.title("Query-Aware Database Operating System")
st.markdown('<p class="subtitle">Every query is analysed with MySQL EXPLAIN before it runs. '
            'Light queries go first, heavy ones last. Compare that with plain first-come-first-served.</p>',
            unsafe_allow_html=True)

# ---------- choose the workload ----------
st.subheader("1. Choose queries")
selected = st.multiselect("Sample queries", SAMPLE_QUERIES, default=SAMPLE_QUERIES,
                          help="Remove any query you don't want to include.")
custom_text = st.text_area("Add your own SQL (one query per line)", height=90,
                           placeholder="SELECT * FROM employees WHERE emp_id = 10")

if st.button("Run simulation", type="primary"):
    custom = [line.strip().rstrip(";") for line in custom_text.split("\n") if line.strip()]
    queries = selected + custom

    if len(queries) < 2:
        st.warning("Pick at least two queries to compare the schedulers.")
    else:
        try:
            with st.spinner("Analysing queries and measuring run times..."):
                fcfs, smart, fcfs_sum, smart_sum = run_comparison(
                    queries, light_limit, heavy_limit, fcfs_memory)
            st.session_state["result"] = (fcfs, smart, fcfs_sum, smart_sum)
        except Exception as error:
            st.session_state.pop("result", None)
            st.error(f"Could not run the simulation. {error}")

# ---------- show results (kept in session_state, so they stay while you click around) ----------
if "result" in st.session_state:
    fcfs, smart, fcfs_sum, smart_sum = st.session_state["result"]
    fcfs_df = to_table(fcfs, "FCFS")
    smart_df = to_table(smart, "Query-Aware")

    st.subheader("2. Result")
    better = percent_better(fcfs_sum["avg_waiting"], smart_sum["avg_waiting"])
    st.markdown(
        f"##### Average waiting time went from **{fcfs_sum['avg_waiting']:.0f} ms** to "
        f"**{smart_sum['avg_waiting']:.0f} ms** ({better:.0f}% lower)"
    )

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Avg waiting", f"{smart_sum['avg_waiting']:.1f} ms",
              f"{smart_sum['avg_waiting'] - fcfs_sum['avg_waiting']:.1f} ms vs FCFS", delta_color="inverse")
    k2.metric("Avg turnaround", f"{smart_sum['avg_turnaround']:.1f} ms",
              f"{smart_sum['avg_turnaround'] - fcfs_sum['avg_turnaround']:.1f} ms vs FCFS", delta_color="inverse")
    k3.metric("Avg memory", f"{smart_sum['avg_memory']:.1f} MB",
              f"{smart_sum['avg_memory'] - fcfs_sum['avg_memory']:.1f} MB vs FCFS", delta_color="inverse")
    k4.metric("Total time", f"{smart_sum['total_time']:.1f} ms",
              "same work, same total", delta_color="off")

    st.markdown("**Execution timeline.** Each bar is one query, numbered by arrival order. "
                "Hover for details, scroll to zoom, drag to pan.")
    st.altair_chart(timeline_chart(fcfs_df, smart_df), width="stretch")

    tab_charts, tab_queries, tab_order, tab_about = st.tabs(
        ["Comparison charts", "Query analysis", "Execution order", "How it works"])

    with tab_charts:
        st.altair_chart(metric_charts(fcfs_sum, smart_sum))
        st.caption("Total time is equal because one simulated CPU does the same work either way. "
                   "The gain is that short queries stop waiting behind heavy ones.")

    with tab_queries:
        counts = smart_df["level"].value_counts()
        c1, c2, c3 = st.columns(3)
        c1.metric("🟢 LIGHT queries", int(counts.get("LIGHT", 0)))
        c2.metric("🟠 MEDIUM queries", int(counts.get("MEDIUM", 0)))
        c3.metric("🔴 HEAVY queries", int(counts.get("HEAVY", 0)))

        show_levels = st.multiselect("Show levels", list(LEVEL_COLORS), default=list(LEVEL_COLORS))
        by_arrival = fcfs_df[fcfs_df["level"].isin(show_levels)]
        show_query_table(by_arrival)

    with tab_order:
        left, right = st.columns(2)
        with left:
            st.markdown("**FCFS: arrival order**")
            show_query_table(fcfs_df)
        with right:
            st.markdown("**Query-Aware: LIGHT, then MEDIUM, then HEAVY**")
            show_query_table(smart_df)

        everything = pd.concat([fcfs_df, smart_df]).drop(columns=["level_label"])
        st.download_button("Download results as CSV", everything.to_csv(index=False),
                           file_name="scheduler_results.csv", mime="text/csv")

    with tab_about:
        st.markdown(f"""
**Pipeline:** SQL query → `EXPLAIN` → estimated rows → level → priority queue → run on MySQL → compare.

| Level | Estimated rows | Priority | Memory (query-aware) |
|---|---|---|---|
| 🟢 LIGHT | below {light_limit:,} | 1 (first) | 10 MB |
| 🟠 MEDIUM | {light_limit:,} to {heavy_limit - 1:,} | 2 | 50 MB |
| 🔴 HEAVY | {heavy_limit:,} or more | 3 (last) | 150 MB |

**FCFS** runs queries in the order they arrive and gives each one {fcfs_memory} MB.

**Fair comparison:** each query is run once on MySQL and its real run time is measured.
Both schedulers then use the same measured times. Only the order and the memory differ.
""")
else:
    st.info("Pick your queries above and click **Run simulation**.")
