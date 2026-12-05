"""Public Streamlit entrypoint for the FDE3021 Group 1 dashboard."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from scipy import stats

ROOT = Path(__file__).resolve().parent
SAMPLE = ROOT / "data" / "wms_clean.csv"
TOKENS_PATH = ROOT / "ssi_tokens.json"

SSI_COLORS = {
    "corporate_red": "#E31B23",
    "header_mid": "#D91F2D",
    "header_end": "#BE202B",
    "crimson": "#B51E2B",
    "burgundy": "#780F17",
    "rose_pink": "#F19AA4",
    "soft_coral": "#FFC5C9",
    "blush_pink": "#FCE8EA",
    "paper": "#FFFFFF",
    "pearl_grey": "#F5F5F5",
    "medium_grey": "#949494",
    "muted": "#60636B",
    "ink": "#171717",
    "rule": "#E5E7EB",
    "ci_dark": "#414141",
}
if TOKENS_PATH.is_file():
    token_colors = json.loads(TOKENS_PATH.read_text(encoding="utf-8")).get("colors", {})
    for src_key, dst_key in [
        ("ink", "ink"),
        ("teal", "crimson"),
        ("ochre", "rose_pink"),
        ("paper", "paper"),
        ("rule", "rule"),
        ("muted", "muted"),
    ]:
        if src_key in token_colors:
            SSI_COLORS[dst_key] = token_colors[src_key]

C = SSI_COLORS
MIN_GROUP_N = 10

st.set_page_config(
    page_title="FDE3021 Group 1 | Management Quality Dashboard",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    f"""
<style>
 :root {{
   --red: {C['corporate_red']};
   --red-mid: {C['header_mid']};
   --red-end: {C['header_end']};
   --crimson: {C['crimson']};
   --burgundy: {C['burgundy']};
   --rose: {C['rose_pink']};
   --coral: {C['soft_coral']};
   --blush: {C['blush_pink']};
   --paper: {C['paper']};
   --pearl: {C['pearl_grey']};
   --grey: {C['medium_grey']};
   --muted: {C['muted']};
   --ink: {C['ink']};
   --rule: {C['rule']};
 }}
 .stApp {{
   background: var(--paper);
   color: var(--ink);
   font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
 }}
 [data-testid='stHeader'], [data-testid='stToolbar'], [data-testid='stSidebar'], [data-testid='collapsedControl'] {{
   display: none !important;
 }}
 .block-container {{
   max-width: 1440px;
   padding-top: 0.75rem !important;
   padding-bottom: 2.2rem !important;
   padding-left: 2rem !important;
   padding-right: 2rem !important;
 }}
 .ssi-header {{
   background: linear-gradient(90deg, var(--red) 0%, var(--red-mid) 50%, var(--red-end) 100%);
   color: #FFFFFF;
   padding: 0.95rem 1.4rem;
   border-radius: 8px;
   display: flex;
   align-items: center;
   justify-content: space-between;
   margin-bottom: 0.95rem;
   box-shadow: 0 3px 10px rgba(120, 15, 23, 0.14);
 }}
 .ssi-header-title {{
   font-size: 1.45rem;
   font-weight: 700;
   letter-spacing: -0.015em;
   line-height: 1.2;
   margin: 0;
   color: #FFFFFF;
 }}
 .ssi-header-badge {{
   font-size: 0.82rem;
   font-weight: 700;
   letter-spacing: 0.08em;
   text-transform: uppercase;
   color: #FFFFFF;
   opacity: 0.96;
   white-space: nowrap;
   padding-left: 1rem;
 }}
 .ssi-takeaway {{
   font-size: 1.55rem;
   font-weight: 700;
   color: var(--ink);
   letter-spacing: -0.02em;
   margin: 0.1rem 0 0.25rem 0;
   line-height: 1.22;
 }}
 .ssi-subtitle {{
   font-size: 0.94rem;
   color: var(--muted);
   margin: 0 0 0.9rem 0;
 }}
 div[data-testid='stVerticalBlockBorderWrapper'] {{
   border: 1px solid var(--rule) !important;
   border-radius: 10px !important;
   background: var(--paper) !important;
   box-shadow: 0 2px 8px rgba(23, 23, 23, 0.04);
   padding: 0.35rem 0.45rem;
 }}
 .stMultiSelect label, .stSelectbox label {{
   color: var(--burgundy) !important;
   font-size: 0.8rem !important;
   font-weight: 700 !important;
   text-transform: uppercase;
   letter-spacing: 0.03em;
 }}
 .stMultiSelect [data-baseweb='select'] > div,
 .stSelectbox [data-baseweb='select'] > div {{
   background: var(--pearl) !important;
   border: 1px solid var(--rule) !important;
   border-radius: 8px !important;
   color: var(--ink) !important;
 }}
 .stMultiSelect [data-baseweb='tag'] {{
   background: var(--crimson) !important;
   color: #FFFFFF !important;
 }}
 .stButton > button {{
   background: var(--paper) !important;
   color: var(--crimson) !important;
   border: 1px solid var(--coral) !important;
   border-radius: 8px !important;
   font-weight: 600 !important;
   width: 100%;
   margin-top: 1.52rem;
 }}
 .stButton > button:hover {{
   background: var(--blush) !important;
   border-color: var(--crimson) !important;
   color: var(--burgundy) !important;
 }}
 .ssi-filter-strip {{
   font-size: 0.85rem;
   color: var(--muted);
   padding: 0.35rem 0.1rem 0.65rem 0.1rem;
   border-bottom: 1px solid var(--rule);
   margin-bottom: 0.85rem;
 }}
 .ssi-filter-strip b {{
   color: var(--ink);
 }}
 .ssi-kpi-grid {{
   display: grid;
   grid-template-columns: repeat(4, minmax(0, 1fr));
   gap: 0.85rem;
   margin-bottom: 0.45rem;
 }}
 .ssi-kpi {{
   background: linear-gradient(135deg, #FFFFFF 0%, var(--blush) 100%);
   border: 1px solid var(--coral);
   border-left: 4px solid var(--crimson);
   border-radius: 10px;
   padding: 0.85rem 1.05rem;
   box-shadow: 0 2px 6px rgba(181, 30, 43, 0.06);
 }}
 .ssi-kpi-value {{
   font-size: 2.05rem;
   font-weight: 800;
   line-height: 1.08;
   color: var(--crimson);
   letter-spacing: -0.02em;
   margin-bottom: 0.25rem;
 }}
 .ssi-kpi-value.primary-red {{
   color: var(--red);
 }}
 .ssi-kpi-value.burgundy {{
   color: var(--burgundy);
 }}
 .ssi-kpi-label {{
   font-size: 0.86rem;
   font-weight: 700;
   color: var(--ink);
   line-height: 1.25;
 }}
 .ssi-kpi-sub {{
   font-size: 0.77rem;
   color: var(--muted);
   margin-top: 0.15rem;
 }}
 .ssi-card-title {{
   font-size: 1.08rem;
   font-weight: 700;
   color: var(--ink);
   margin: 0.1rem 0 0.15rem 0;
 }}
 .ssi-card-note {{
   font-size: 0.84rem;
   color: var(--muted);
   margin: 0 0 0.35rem 0;
 }}
 .ssi-callout {{
   background: linear-gradient(90deg, var(--blush) 0%, #FFF7F8 100%);
   border-left: 4px solid var(--burgundy);
   border-top: 1px solid var(--coral);
   border-right: 1px solid var(--coral);
   border-bottom: 1px solid var(--coral);
   border-radius: 0 8px 8px 0;
   padding: 0.75rem 1rem;
   margin: 0.85rem 0 0.75rem 0;
 }}
 .ssi-callout-title {{
   font-size: 0.8rem;
   font-weight: 800;
   letter-spacing: 0.05em;
   color: var(--burgundy);
   text-transform: uppercase;
   margin-bottom: 0.2rem;
 }}
 .ssi-callout-body {{
   font-size: 0.88rem;
   color: var(--ink);
   margin: 0;
 }}
 .ssi-footer {{
   border-top: 1px solid var(--rule);
   padding-top: 0.65rem;
   margin-top: 0.35rem;
   display: flex;
   justify-content: space-between;
   align-items: center;
   font-size: 0.8rem;
   color: var(--muted);
 }}
 .ssi-footer a {{
   color: var(--crimson);
   text-decoration: none;
   font-weight: 600;
 }}
 @media (max-width: 900px) {{
   .ssi-kpi-grid {{
     grid-template-columns: repeat(2, minmax(0, 1fr));
   }}
 }}
</style>
""",
    unsafe_allow_html=True,
)

st.markdown(
    """
<div class="ssi-header">
  <div class="ssi-header-title">FDE3021 &nbsp;|&nbsp; Education and management practice in manufacturing</div>
  <div class="ssi-header-badge">GROUP 1</div>
</div>
<div class="ssi-takeaway">Explore how education shares and management practices move together across firms</div>
<div class="ssi-subtitle">World Management Survey textbook cross-section &middot; 24 countries &middot; Analysis waves 2005&ndash;2015 (267 raw 2004 records lacked education shares).</div>
""",
    unsafe_allow_html=True,
)

if not SAMPLE.is_file():
    st.error("Required deployment data file is missing: data/wms_clean.csv.")
    st.stop()


@st.cache_data
def read_sample(path, modified_ns):
    """Refresh automatically after the group notebook replaces the clean CSV."""
    return pd.read_csv(path)


sample = read_sample(SAMPLE, SAMPLE.stat().st_mtime_ns)
size_cut = sample.emp_firm.median()

st.session_state.setdefault("f_countries", [])
st.session_state.setdefault("f_sizes", [])
st.session_state.setdefault("f_owners", [])
st.session_state.setdefault("f_edu", "Managers")


def _reset_filters():
    st.session_state["f_countries"] = []
    st.session_state["f_sizes"] = []
    st.session_state["f_owners"] = []
    st.session_state["f_edu"] = "Managers"


f1, f2, f3, f4, f5 = st.columns([2.2, 1.55, 2.0, 1.35, 0.9], gap="small")
with f1:
    countries = st.multiselect(
        "Country",
        sorted(sample.country.unique()),
        key="f_countries",
        placeholder="All 24 countries",
    )
with f2:
    sizes = st.multiselect(
        "Firm size",
        ["Below median", "At or above median"],
        key="f_sizes",
        placeholder="All sizes",
        help=f"Full-sample median: {size_cut:,.0f} employees (ties in higher group).",
    )
with f3:
    owners = st.multiselect(
        "Ownership",
        sorted(sample.ownership.unique()),
        key="f_owners",
        placeholder="All ownership",
    )
with f4:
    education_label = st.selectbox(
        "Education measure",
        ["Managers", "Non-managers"],
        key="f_edu",
    )
with f5:
    st.button("Reset", on_click=_reset_filters, help="Clear all filters back to the full 9,434-firm sample.")

visible = sample.copy()
for column, selection in [("country", countries), ("size_group", sizes), ("ownership", owners)]:
    if selection:
        visible = visible.loc[visible[column].isin(selection)]

country_state = ", ".join(countries) if countries else "All 24 countries"
size_state = ", ".join(sizes) if sizes else "All sizes"
owner_state = ", ".join(owners) if owners else "All ownership"
st.markdown(
    f'<div class="ssi-filter-strip"><b>Active cohort:</b> {country_state} &nbsp;/&nbsp; '
    f'{size_state} &nbsp;/&nbsp; {owner_state} &nbsp;/&nbsp; <b>{education_label}</b>'
    f' &nbsp;&middot;&nbsp; 2005&ndash;2015</div>',
    unsafe_allow_html=True,
)

if visible.empty:
    st.warning("No firms match these filters. Click Reset or clear a selection to widen the sample.")
    st.stop()

share_of_clean = 100.0 * len(visible) / len(sample)
st.markdown(
    f"""
<div class="ssi-kpi-grid">
  <div class="ssi-kpi">
    <div class="ssi-kpi-value">{len(visible):,}</div>
    <div class="ssi-kpi-label">Firms in view</div>
    <div class="ssi-kpi-sub">{share_of_clean:.1f}% of {len(sample):,} clean firms</div>
  </div>
  <div class="ssi-kpi">
    <div class="ssi-kpi-value primary-red">{visible.management.mean():.2f} / 5</div>
    <div class="ssi-kpi-label">Mean management score</div>
    <div class="ssi-kpi-sub">SD = {visible.management.std():.2f} &middot; 1&ndash;5 WMS scale</div>
  </div>
  <div class="ssi-kpi">
    <div class="ssi-kpi-value">{visible.degree_m.mean():.2f}%</div>
    <div class="ssi-kpi-label">Manager education</div>
    <div class="ssi-kpi-sub">Mean firm-level college share</div>
  </div>
  <div class="ssi-kpi">
    <div class="ssi-kpi-value burgundy">{visible.degree_nm.mean():.2f}%</div>
    <div class="ssi-kpi-label">Workforce education</div>
    <div class="ssi-kpi-sub">Mean non-manager college share</div>
  </div>
</div>
""",
    unsafe_allow_html=True,
)
st.caption("Education KPIs are averages of firm-level shares, not percentages of all employees.")
if len(visible) < MIN_GROUP_N:
    st.warning("Fewer than 10 firms match. Read the descriptive views below as context only.")

edu = "degree_m" if education_label == "Managers" else "degree_nm"
edu_color = C["crimson"] if edu == "degree_m" else C["rose_pink"]
threshold = sample[edu].median()
order = ["Below median", "At or above median"]
visible = visible.assign(education_group=np.where(visible[edu] < threshold, *order))


def render_chart(fig, height=320):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=12, r=16, t=12, b=34),
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", color=C["ink"], size=12),
        paper_bgcolor=C["paper"],
        plot_bgcolor=C["paper"],
        showlegend=False,
    )
    fig.update_xaxes(
        showline=True,
        linecolor=C["rule"],
        gridcolor=C["rule"],
        zeroline=False,
        tickfont=dict(color=C["ink"]),
        title_font=dict(color=C["ink"]),
    )
    fig.update_yaxes(
        showline=True,
        linecolor=C["rule"],
        gridcolor=C["rule"],
        zeroline=False,
        tickfont=dict(color=C["ink"]),
        title_font=dict(color=C["ink"]),
    )
    st.plotly_chart(fig, width="stretch", config={"displaylogo": False})


row1_left, row1_right = st.columns([1.25, 1.0], gap="medium")
with row1_left:
    with st.container(border=True):
        st.markdown('<div class="ssi-card-title">Management score distribution</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="ssi-card-note">Firm counts in 0.5-point intervals on the WMS 1&ndash;5 scale; dashed line marks the selected-sample mean.</div>',
            unsafe_allow_html=True,
        )
        histogram = px.histogram(
            visible,
            x="management",
            range_x=[1, 5],
            labels={"management": "Management score (1–5)"},
            color_discrete_sequence=[C["corporate_red"]],
        )
        histogram.update_traces(xbins=dict(start=1.0, end=5.0, size=0.5), marker_line_color=C["paper"], marker_line_width=1.2)
        histogram.update_layout(bargap=0.06)
        mean_score = visible.management.mean()
        histogram.add_vline(
            x=mean_score,
            line_dash="dash",
            line_color=C["burgundy"],
            line_width=1.8,
            annotation_text=f"Mean {mean_score:.2f}",
            annotation_position="top right",
            annotation_font_color=C["burgundy"],
        )
        histogram.update_yaxes(title="Firms")
        render_chart(histogram, height=310)

with row1_right:
    with st.container(border=True):
        st.markdown('<div class="ssi-card-title">Mean management score by education group</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="ssi-card-note">{education_label}: below {threshold:g}% vs. at or above {threshold:g}% (full-sample median; ties in higher group).</div>',
            unsafe_allow_html=True,
        )
        groups = visible.groupby("education_group").management.agg(n="size", mean="mean", sd="std")
        groups = groups[groups.n >= MIN_GROUP_N].reset_index()
        if groups.empty:
            st.info("No education group has at least 10 firms in this selection.")
        else:
            groups["ci"] = stats.t.ppf(0.975, groups.n - 1) * groups.sd / np.sqrt(groups.n)
            groups["label"] = groups["mean"].map(lambda v: f"{v:.3f}")
            bar = px.bar(
                groups,
                x="education_group",
                y="mean",
                color="education_group",
                text="label",
                error_y="ci",
                hover_data=["n"],
                category_orders={"education_group": order},
                color_discrete_map={
                    "Below median": C["medium_grey"],
                    "At or above median": edu_color,
                },
                labels={"education_group": "", "mean": "Mean management score"},
                range_y=[0, 5],
            )
            bar.update_traces(
                error_y=dict(color=C["ci_dark"], thickness=1.6, width=6),
                textposition="outside",
                textfont=dict(color=C["ink"], size=12),
                width=0.52,
            )
            bar.update_xaxes(title=None)
            render_chart(bar, height=286)
            st.caption("95% intervals for group means (CI in #414141; not the Welch gap interval). Groups with n < 10 omitted.")

row2_left, row2_right = st.columns([1.0, 1.25], gap="medium")
with row2_left:
    with st.container(border=True):
        st.markdown('<div class="ssi-card-title">Education and management across firms</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="ssi-card-note">Each dot represents one firm; dense regions indicate common credential&ndash;practice combinations.</div>',
            unsafe_allow_html=True,
        )
        x_label = "Managers with college degrees (%)" if edu == "degree_m" else "Non-managers with college degrees (%)"
        dot_opacity = 0.24 if edu == "degree_m" else 0.42
        dots = px.scatter(
            visible,
            x=edu,
            y="management",
            opacity=dot_opacity,
            render_mode="webgl",
            labels={edu: x_label, "management": "Management score"},
            color_discrete_sequence=[edu_color],
        )
        dots.update_xaxes(range=[-2, 102])
        dots.update_yaxes(range=[1, 5])
        render_chart(dots, height=390)

with row2_right:
    with st.container(border=True):
        st.markdown('<div class="ssi-card-title">Country benchmarking</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="ssi-card-note">Descriptive country means (n &ge; 10); crimson marks countries at or above the view mean, dashed line marks view mean.</div>',
            unsafe_allow_html=True,
        )
        by_country = visible.groupby("country").management.agg(n="size", mean="mean").reset_index()
        by_country = by_country[by_country.n >= MIN_GROUP_N].sort_values("mean")
        if by_country.empty:
            st.info("No country has at least 10 firms in this selection.")
        else:
            view_mean = visible.management.mean()
            by_country["band"] = np.where(by_country["mean"] >= view_mean, "At or above view mean", "Below view mean")
            by_country["label"] = by_country["mean"].map(lambda v: f"{v:.2f}")
            chart_height = max(390, 22 * len(by_country))
            ranked = px.bar(
                by_country,
                x="mean",
                y="country",
                color="band",
                text="label",
                orientation="h",
                hover_data=["n"],
                range_x=[0, 5],
                height=chart_height,
                color_discrete_map={
                    "At or above view mean": C["crimson"],
                    "Below view mean": C["medium_grey"],
                },
                labels={"country": "", "mean": "Mean management score"},
            )
            ranked.update_traces(textposition="outside", textfont=dict(color=C["ink"], size=11))
            ranked.add_vline(x=view_mean, line_dash="dash", line_color=C["burgundy"], line_width=1.4)
            ranked.update_yaxes(title=None)
            render_chart(ranked, height=chart_height)

st.markdown(
    """
<div class="ssi-callout">
  <div class="ssi-callout-title">Evidence boundary</div>
  <p class="ssi-callout-body">
    Filters update descriptive distributions and means only; they do not re-estimate the adjusted Country FE regression slopes
    (+0.035 manager education, +0.028 non-manager education per +10 pp; N = 9,434; R&sup2; = 0.317; HC1 SE in Group 1_Analysis.ipynb).
    Cross-sectional associations do not establish causal training effects.
  </p>
</div>
<div class="ssi-footer">
  <span>WMS textbook cross-section (B&eacute;k&eacute;s &amp; K&eacute;zdi, 2021) &middot; Group 1 calculations &middot; Clean N = 9,434</span>
  <a href="https://gabors-data-analysis.com/datasets/wms-management-survey/" target="_blank">WMS data &amp; codebook &rarr;</a>
</div>
""",
    unsafe_allow_html=True,
)
