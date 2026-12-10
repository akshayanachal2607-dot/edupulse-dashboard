# app.py - EduPulse: Explainable Early Warning Dashboard (Streamlit)
import os

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from analysis import analyze, summarize
from config import ATTENDANCE_MIN, AVERAGE_MIN, DECLINE_DROP, PASS_MARK
from validation import TEST_COLUMNS, DataValidationError, load_and_validate

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CSV = os.path.join(BASE_DIR, "students.csv")

LEVEL_COLORS = {"Low": "#16b57a", "Medium": "#f2a600", "High": "#dc3c3d"}
TEST_LABELS = ["Test 1", "Test 2", "Test 3", "Test 4"]

st.set_page_config(page_title="EduPulse Dashboard", page_icon="📊", layout="wide")

# ---------------- Styling (background, header, cards) ----------------
st.markdown(
    """
<style>
.stApp { background: #eceffa; color: #1c2340; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1rem; max-width: 1200px; }
[data-testid="stWidgetLabel"] p, .stMarkdown p, h3, h4 { color: #1c2340; }

.hero {
  background: linear-gradient(90deg, #0b2a6f 0%, #1a45a8 100%);
  color: #ffffff; padding: 18px 28px; border-radius: 12px 12px 48px 12px;
  margin-bottom: 14px;
}
.hero h1 { color: #ffffff; font-size: 1.5rem; margin: 0; padding: 0; }
.hero p { color: #cfd8f5; font-size: 0.85rem; margin: 4px 0 0 0; }

.cards { display: grid; grid-template-columns: repeat(6, 1fr); gap: 12px; margin: 12px 0 16px; }
@media (max-width: 900px) { .cards { grid-template-columns: repeat(2, 1fr); } }
.card { border-radius: 10px; padding: 12px 14px; color: #ffffff; }
.card .label { font-size: 0.75rem; opacity: 0.9; }
.card .value { font-size: 1.7rem; font-weight: 600; line-height: 1.2; }
.card .sub { font-size: 0.7rem; opacity: 0.85; }
.c-white { background: #ffffff; color: #1c2340; border: 2px solid #e0566b; }
.c-blue { background: linear-gradient(135deg, #1b4fc4, #2b6be0); }
.c-cyan { background: linear-gradient(135deg, #1b90d1, #31b0e8); }
.c-green { background: linear-gradient(135deg, #12a870, #22c58b); }
.c-pink { background: linear-gradient(135deg, #d9475f, #ee6b80); }
.c-purple { background: linear-gradient(135deg, #7d3aa8, #a259c9); }

div[data-testid="stPlotlyChart"] {
  background: #ffffff; border-radius: 12px; padding: 8px;
  box-shadow: 0 1px 3px rgba(20, 30, 80, 0.08);
}
div[data-testid="stVerticalBlockBorderWrapper"] { background: #ffffff; border-radius: 12px; }
.section { font-weight: 600; font-size: 1.05rem; margin: 18px 0 6px; color: #1c2340; }
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="hero">
  <h1>EduPulse: Early Warning Dashboard</h1>
  <p>Explainable at-risk student detection from scores and attendance</p>
</div>
""",
    unsafe_allow_html=True,
)

# ---------------- Data loading ----------------
uploaded = st.file_uploader("Upload a student CSV (optional, default is students.csv)", type="csv")
try:
    clean = load_and_validate(uploaded if uploaded is not None else DEFAULT_CSV)
except DataValidationError as err:
    st.error("The CSV has problems. Fix these and upload again:")
    for msg in err.errors[:15]:
        st.write(f"- {msg}")
    if len(err.errors) > 15:
        st.write(f"...and {len(err.errors) - 15} more")
    st.stop()

# ---------------- What-if filters ----------------
with st.container(border=True):
    st.markdown("**What-if thresholds** (move the sliders, the dashboard updates live)")
    f1, f2, f3 = st.columns(3)
    attendance_min = f1.slider("Minimum attendance (%)", 50, 90, ATTENDANCE_MIN)
    average_min = f2.slider("Minimum average score", 20, 60, AVERAGE_MIN)
    decline_drop = f3.slider("Decline alert (marks dropped)", 5, 30, DECLINE_DROP)

df = analyze(clean, attendance_min, average_min, decline_drop)
stats = summarize(df)
pass_rate = round((df["average"] >= PASS_MARK).mean() * 100)
avg_attendance = round(df["attendance_pct"].mean(), 1)

# ---------------- Summary cards ----------------
st.markdown(
    f"""
<div class="cards">
  <div class="card c-white"><div class="label">Total students</div>
    <div class="value">{stats['total_students']}</div><div class="sub">in this file</div></div>
  <div class="card c-blue"><div class="label">Class average</div>
    <div class="value">{stats['class_average']}</div><div class="sub">across 4 tests</div></div>
  <div class="card c-cyan"><div class="label">Avg attendance</div>
    <div class="value">{avg_attendance}%</div><div class="sub">whole class</div></div>
  <div class="card c-green"><div class="label">Pass rate</div>
    <div class="value">{pass_rate}%</div><div class="sub">average &ge; {PASS_MARK}</div></div>
  <div class="card c-pink"><div class="label">At risk</div>
    <div class="value">{stats['at_risk_count']}</div><div class="sub">at least one rule hit</div></div>
  <div class="card c-purple"><div class="label">High risk</div>
    <div class="value">{stats['high_risk_count']}</div><div class="sub">needs attention first</div></div>
</div>
""",
    unsafe_allow_html=True,
)

# ---------------- Charts row 1 ----------------
def chart_layout(fig, title, height=330):
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color="#1c2340"), x=0.02),
        height=height, margin=dict(l=40, r=20, t=50, b=40),
        paper_bgcolor="#ffffff", plot_bgcolor="#ffffff",
        font=dict(color="#1c2340"),
        legend=dict(orientation="h", y=1.12, x=0.55),
    )
    fig.update_xaxes(gridcolor="#eef0f6")
    fig.update_yaxes(gridcolor="#eef0f6")
    return fig


col_a, col_b = st.columns(2)

with col_a:
    trend = go.Figure()
    trend.add_trace(go.Scatter(
        x=TEST_LABELS, y=df[TEST_COLUMNS].mean().round(1).tolist(), name="Whole class",
        mode="lines+markers", line=dict(color="#2b6be0", width=2.5),
        fill="tozeroy", fillcolor="rgba(43,107,224,0.08)"))
    at_risk_df = df[df["at_risk"]]
    if not at_risk_df.empty:
        trend.add_trace(go.Scatter(
            x=TEST_LABELS, y=at_risk_df[TEST_COLUMNS].mean().round(1).tolist(),
            name="At-risk group", mode="lines+markers",
            line=dict(color="#dc3c3d", width=2.5, dash="dash"), marker=dict(symbol="square")))
    trend.update_yaxes(range=[0, 100], title="Average score")
    st.plotly_chart(chart_layout(trend, "Average score per test"), width="stretch")

with col_b:
    scatter = px.scatter(
        df, x="attendance_pct", y="average", color="risk_level",
        color_discrete_map=LEVEL_COLORS, category_orders={"risk_level": ["Low", "Medium", "High"]},
        hover_data=["student_id", "name", "risk_score"], labels={
            "attendance_pct": "Attendance (%)", "average": "Average score", "risk_level": "Risk"})
    scatter.update_traces(marker=dict(size=10, line=dict(width=1, color="#ffffff")))
    scatter.add_vline(x=attendance_min, line_dash="dot", line_color="#8a90a8")
    scatter.add_hline(y=average_min, line_dash="dot", line_color="#8a90a8")
    st.plotly_chart(chart_layout(scatter, "Attendance vs average score"), width="stretch")

# ---------------- Charts row 2 ----------------
col_c, col_d = st.columns(2)

with col_c:
    counts = df["risk_level"].value_counts().reindex(["Low", "Medium", "High"], fill_value=0)
    bars = go.Figure(go.Bar(
        x=counts.index.tolist(), y=counts.values.tolist(),
        marker_color=[LEVEL_COLORS[k] for k in counts.index], text=counts.values.tolist(),
        textposition="outside"))
    bars.update_yaxes(title="Students")
    st.plotly_chart(chart_layout(bars, "Students by risk level"), width="stretch")

with col_d:
    options = df.sort_values("risk_score", ascending=False)
    labels = (options["student_id"] + " - " + options["name"]).tolist()
    chosen = st.selectbox("Pick a student to inspect", labels)
    row = options.iloc[labels.index(chosen)]
    one = go.Figure()
    one.add_trace(go.Scatter(x=TEST_LABELS, y=[row[c] for c in TEST_COLUMNS], name=row["name"],
                             mode="lines+markers", line=dict(color="#7d3aa8", width=2.5)))
    one.add_trace(go.Scatter(x=TEST_LABELS, y=df[TEST_COLUMNS].mean().round(1).tolist(),
                             name="Class average", mode="lines",
                             line=dict(color="#9aa3c0", width=2, dash="dot")))
    one.update_yaxes(range=[0, 100], title="Score")
    st.plotly_chart(chart_layout(one, "Student vs class average", height=270),
                    width="stretch")
    st.caption(f"Risk: {row['risk_level']} (score {row['risk_score']}). "
               f"Why: {row['reasons']}. Recovery: {row['recovery_target']}")

# ---------------- At-risk table + export ----------------
st.markdown('<div class="section">At-risk students</div>', unsafe_allow_html=True)
table_cols = ["student_id", "name", "attendance_pct", "average", "risk_score",
              "risk_level", "reasons", "recovery_target"]
flagged = df[df["at_risk"]].sort_values("risk_score", ascending=False)[table_cols]

if flagged.empty:
    st.success("No students are flagged with the current thresholds.")
else:
    st.dataframe(flagged, width="stretch", hide_index=True)
    st.download_button("Download at-risk list (CSV)", flagged.to_csv(index=False).encode("utf-8"),
                       file_name="at_risk_students.csv", mime="text/csv")